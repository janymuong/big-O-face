'''
Training diagnostics: inspect activations and gradients to see why a model
isn't learning.

    compute_activation_stats: per Linear layer, mean / std / dead_fraction of
                              the layer's output
    compute_gradient_stats:   per Linear layer, mean / std / L2 norm of the
                              weight gradient
    diagnose:                 classify health from those stats, in priority
                              order: dead -> exploding -> vanishing -> healthy

Method: a forward hook on every nn.Linear records its output as the forward
pass runs. This gives the same result as looping "for layer in model" on a
Sequential, and it also works for custom modules.

Gotchas:
- The recorded output is the Linear's pre-activation (before ReLU). A neuron is
  dead if that output is <= 0 for EVERY sample in the batch, so the check is
  .all(dim=0) over the batch, not .any().
- tensor.std() is the unbiased (n-1) std, and a single-element tensor gives
  nan. Weight gradients here always have several elements.
- Activation stats run under torch.no_grad(). Gradient stats must NOT, since
  backward needs the graph.
- Call model.zero_grad() before the forward/backward pass, or the gradients
  accumulate across calls and the stats drift.
- The stats are rounded to 4 decimals before diagnose sees them, so the
  1e-5 vanishing threshold effectively means "norm below 5e-5" (it rounds to
  0.0).
- Thresholds are strict (>, <), so exactly 0.5, 1000, 1e-5, 0.1 and 10.0 are
  all still healthy.
- Priority order matters: a model that is both dead and exploding reports
  'dead_neurons'. And a small std is checked before a large one.
- Step 3 looks only at the LAST layer's gradient norm, as the problem
  specifies. In practice vanishing usually shows first in the earliest layers.
- compute_gradient_stats leaves .grad populated on the model afterwards.

Rules of thumb these catch:
- std ~ 1.4 per layer with Kaiming + ReLU is healthy: the variance is
  preserved (see weight_init.py).
- N(0, 10) weights give std ~ 56 in the first layer and explode.
- Tiny weights give activations and gradients that shrink to nothing.

Complexity: one forward (plus one backward) pass, O(model size * batch).
'''

from typing import Dict, List

import torch
import torch.nn as nn


class Solution:

    def compute_activation_stats(self, model: nn.Module, x: torch.Tensor) -> List[Dict[str, float]]:
        stats: List[Dict[str, float]] = []

        def hook(module, inputs, output):
            out = output.detach()
            flat = out.reshape(-1, out.shape[-1])  # (samples, neurons)
            stats.append({
                "mean": round(out.mean().item(), 4),
                "std": round(out.std().item(), 4),
                "dead_fraction": round((flat <= 0).all(dim=0).float().mean().item(), 4),
            })

        handles = [
            m.register_forward_hook(hook)
            for m in model.modules()
            if isinstance(m, nn.Linear)
        ]
        try:
            with torch.no_grad():
                model(x)
        finally:
            for h in handles:
                h.remove()
        return stats

    def compute_gradient_stats(self, model: nn.Module, x: torch.Tensor, y: torch.Tensor) -> List[Dict[str, float]]:
        model.zero_grad()
        loss = nn.MSELoss()(model(x), y)
        loss.backward()

        stats: List[Dict[str, float]] = []
        for m in model.modules():
            if isinstance(m, nn.Linear):
                g = m.weight.grad
                stats.append({
                    "mean": round(g.mean().item(), 4),
                    "std": round(g.std().item(), 4),
                    "norm": round(torch.norm(g).item(), 4),
                })
        return stats

    def diagnose(self, activation_stats: List[Dict[str, float]], gradient_stats: List[Dict[str, float]]) -> str:
        if any(s["dead_fraction"] > 0.5 for s in activation_stats):
            return "dead_neurons"
        if any(s["norm"] > 1000 for s in gradient_stats):
            return "exploding_gradients"
        if gradient_stats and gradient_stats[-1]["norm"] < 1e-5:
            return "vanishing_gradients"
        if any(s["std"] < 0.1 for s in activation_stats):
            return "vanishing_gradients"
        if any(s["std"] > 10.0 for s in activation_stats):
            return "exploding_gradients"
        return "healthy"
