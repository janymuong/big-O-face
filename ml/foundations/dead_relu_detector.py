'''
Dead ReLU Detector: find neurons that output 0 for every sample, then suggest
a fix from the pattern across layers.

    detect_dead_neurons: per nn.ReLU, the fraction of neurons whose OUTPUT is 0
                         for every sample in the batch
    suggest_fix:         priority-ordered rules over those fractions

A dead neuron has pre-activation <= 0 for the whole batch, so ReLU gives 0 and
its gradient is 0, so its weights never update; it can't recover.

NOTE:
Same idea as dead_fraction in training_diagnostics.py, with two differences:
that one hooked nn.Linear and checked pre-activation <= 0, this one hooks
nn.ReLU and checks output == 0. The two tests are equivalent. Here the result
is a flat list of fractions, one per ReLU.

Gotchas:
- "Dead" is .all(dim=0) over the batch: 0 for EVERY sample. A neuron that
  fires for even one sample is alive. Using .any() would flip the meaning.
- A forward hook on nn.ReLU records the output while the forward pass runs.
  That also works when the ReLU is inplace=True, as long as you read the
  output inside the hook.
- Run under torch.no_grad(), and remove the hooks afterwards (try/finally),
  or they keep firing on every later forward pass.
- Rule order matters. A layer at 0.6 returns 'use_leaky_relu' even if the
  first layer is also over 0.3.
- Thresholds are strict: exactly 0.5 is not "severe", exactly 0.3 is not
  "early-layer death". With rounded fractions these edge values do occur.
- "Strictly increasing with depth" means every layer is higher than the one
  before it. A tie (0.2, 0.2) breaks the pattern.
- Rules 4 and 5 both return 'healthy', so a network that matches no critical
  pattern is healthy even when max dead fraction is above 0.1.
- Dead neurons cascade: a dead neuron removes an input from the next layer,
  which raises the chance that its neurons die too. That's why a rising
  profile across depth points at the learning rate.

Complexity: one forward pass, O(model size * batch).
'''

from typing import List

import torch
import torch.nn as nn


class Solution:

    def detect_dead_neurons(self, model: nn.Module, x: torch.Tensor) -> List[float]:
        fractions: List[float] = []

        def hook(module, inputs, output):
            out = output.detach()
            flat = out.reshape(-1, out.shape[-1])  # (samples, neurons)
            dead = (flat == 0).all(dim=0)
            fractions.append(round(dead.float().mean().item(), 4))

        handles = [
            m.register_forward_hook(hook)
            for m in model.modules()
            if isinstance(m, nn.ReLU)
        ]
        try:
            with torch.no_grad():
                model(x)
        finally:
            for h in handles:
                h.remove()
        return fractions

    def suggest_fix(self, dead_fractions: List[float]) -> str:
        if not dead_fractions:
            return "healthy"

        if any(f > 0.5 for f in dead_fractions):
            return "use_leaky_relu"
        if dead_fractions[0] > 0.3:
            return "reinitialize"

        increasing = all(a < b for a, b in zip(dead_fractions, dead_fractions[1:]))
        if increasing and dead_fractions[-1] > 0.1:
            return "reduce_learning_rate"

        return "healthy"