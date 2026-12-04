'''
Single neuron forward pass: output = activation(w . x + b)

Two steps:
1. Linear:     z = dot(w, x) + b      (linear regression for a sample)
2. Activation: a = f(z)               (sigmoid or relu)

A neuron is linear regression plus a nonlinearity. Stack many of them in
layers and you get a neural network.

Gotchas:
- np.dot(w, x) gives a scalar for two 1D arrays. No sum loop needed.
- Use np.maximum(0, z), not max(0, z): both work on a scalar, but np.maximum
  also handles arrays when this extends to a whole layer.
- Reject unknown activation names instead of silently returning None.
- Return float(...), since np.round on a numpy scalar returns np.float64.

Complexity: O(n) time, O(1) extra space for n inputs.
'''

import numpy as np
from numpy.typing import NDArray


class Solution:

    def forward(
        self,
        x: NDArray[np.float64],
        w: NDArray[np.float64],
        b: float,
        activation: str,
    ) -> float:
        x = np.asarray(x, dtype=np.float64)
        w = np.asarray(w, dtype=np.float64)

        z = np.dot(w, x) + b

        if activation == "sigmoid":
            a = 1 / (1 + np.exp(-z))
        elif activation == "relu":
            a = np.maximum(0, z)
        else:
            raise ValueError(f"unknown activation: {activation!r}")

        return round(float(a), 5)