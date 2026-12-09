'''
Weight initialization: Xavier, Kaiming, and a diagnostic.

Idea: choose the weight std so the variance of activations neither explodes
nor vanishes as it passes through many layers.

    Xavier (sigmoid/tanh): std = sqrt(2 / (fan_in + fan_out))
    Kaiming (ReLU):        std = sqrt(2 / fan_in)

Why the factor of 2 in Kaiming: ReLU zeroes about half the pre-activations,
which halves the second moment E[a^2] each layer. A weight variance of
2 / fan_in cancels that exactly, so E[a^2] stays roughly constant.

Why plain N(0, 1) fails: each layer multiplies the variance by about
fan_in * Var(w) = fan_in (and then ~1/2 for ReLU). With fan_in = 256 the
std grows ~11x per layer, so it explodes within a few layers.

Gotchas:
- Shape is (fan_out, fan_in), the same layout as nn.Linear and the
  multi-layer backprop problem. The forward pass is x @ W.T.
- torch.randn(fan_out, fan_in) * std, not torch.normal(...) or an in-place
  nn.init call, because the expected values depend on the exact draw order.
- check_activations must sample ALL weights first (in layer order), then x,
  from one seed. Calling xavier_init / kaiming_init inside it would reseed
  and round, which changes every number.
- Layer 0 is (hidden_dim, input_dim). The rest are (hidden_dim, hidden_dim).
  fan_in/fan_out for the std come from each matrix's own shape.
- x.std() is the sample std (unbiased). It's the default, so leave it alone.
- No biases anywhere.

Complexity: O(num_layers * hidden_dim^2) time and space for the diagnostic.
'''
import math
from typing import List

import torch


class Solution:

    def xavier_init(self, fan_in: int, fan_out: int) -> List[List[float]]:
        torch.manual_seed(0)
        std = math.sqrt(2 / (fan_in + fan_out))
        W = torch.randn(fan_out, fan_in) * std
        return torch.round(W * 10**4).div(10**4).tolist()

    def kaiming_init(self, fan_in: int, fan_out: int) -> List[List[float]]:
        torch.manual_seed(0)
        std = math.sqrt(2 / fan_in)
        W = torch.randn(fan_out, fan_in) * std
        return torch.round(W * 10**4).div(10**4).tolist()

    def check_activations(
        self, num_layers: int, input_dim: int, hidden_dim: int, init_type: str
    ) -> List[float]:
        if init_type not in ("xavier", "kaiming", "random"):
            raise ValueError(f"unknown init_type: {init_type!r}")

        torch.manual_seed(0)

        def std_for(fan_in: int, fan_out: int) -> float:
            if init_type == "xavier":
                return math.sqrt(2 / (fan_in + fan_out))
            if init_type == "kaiming":
                return math.sqrt(2 / fan_in)
            return 1.0

        # 1. all weights first, in layer order
        weights = []
        in_dim = input_dim
        for _ in range(num_layers):
            weights.append(torch.randn(hidden_dim, in_dim) * std_for(in_dim, hidden_dim))
            in_dim = hidden_dim

        # 2. then the input, continuing the same random stream
        x = torch.randn(1, input_dim)

        # 3. forward, recording the std after each layer
        stds = []
        for W in weights:
            x = torch.relu(x @ W.T)
            stds.append(round(x.std().item(), 2))
        return stds