'''
PSET: https://neetcode.io/problems/mlp-from-scratch/question
MLP (a 2-layer perceptron): x -> Linear(W1,b1) -> ReLU -> Linear(W2,b2) -> y_hat(output)

MLP forward pass: h_i = ReLU(h_{i-1} @ W_i + b_i), identity on the last layer.

Loop over (W, b) pairs:
    h = h @ W + b
    if this is not the last layer: h = max(0, h)

Gotchas:
- NOTE: here weights are (in, out) and the layer is h @ W + b.
  Same math, transposed storage.
- No ReLU on the output layer. Clipping it would stop the network from
  predicting negative values.
- Without the ReLU between layers, the whole stack collapses to one matrix
  (W1 @ W2 @ ...), so extra layers add nothing. The nonlinearity is what
  gives depth its power.

Complexity: O(sum of in_i * out_i) time, O(max layer width) extra space.
'''

import numpy as np
from numpy.typing import NDArray
from typing import List


class Solution:
    def forward(
        self,
        x: NDArray[np.float64],
        weights: List[NDArray[np.float64]],
        biases: List[NDArray[np.float64]],
    ) -> NDArray[np.float64]:
        h = np.asarray(x, dtype=np.float64)
        last = len(weights) - 1

        for i, (W, b) in enumerate(zip(weights, biases)):
            h = h @ np.asarray(W, dtype=np.float64) + np.asarray(b, dtype=np.float64)
            if i < last:
                h = np.maximum(0, h)

        return np.round(h, 5)
