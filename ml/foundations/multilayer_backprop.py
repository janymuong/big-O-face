'''
Backprop through a 2-layer MLP: x -> Linear(W1,b1) -> ReLU -> Linear(W2,b2) -> y_hat
Loss: MSE = mean((y_hat - y)^2), averaged over the output dimension.

forward:
    z1 = W1 @ x + b1          (same as x @ W1.T + b1 for a single sample)
    a1 = max(0, z1)
    z2 = W2 @ a1 + b2         (this is y_hat; no activation on the output)

backward, one chain-rule link at a time (working from the loss backward):
    dz2 = 2 * (z2 - y) / n    n = number of outputs, from the mean in MSE
    dW2 = outer(dz2, a1)      each weight's gradient = its output grad * its input
    db2 = dz2
    da1 = W2.T @ dz2          route the gradient back through the weights
    dz1 = da1 * (z1 > 0)      ReLU derivative is a 0/1 mask
    dW1 = outer(dz1, x)
    db1 = dz1

main take-home: pattern for any linear layer z = W @ a + b:
    dW = outer(dz, a),  db = dz,  da_prev = W.T @ dz

gotchas:
- the 2/n factor: the 2 comes from the square, the 1/n from the mean. In the
  single-neuron problem the loss was 0.5 * (...)^2, so the 2 cancelled. Here
  it doesn't.
- the mask uses z1 > 0 (pre-activation), so a neuron exactly at 0 passes no
  gradient.
- a dead neuron with z1 <= 0 for this input gets zero gradient on its whole row of
  W1 and its b1 entry. if that happens for every input, it never learns again
  (a "dead" ReLU).
- Shapes: dW1 is (hidden, input), dW2 is (output, hidden). each gradient has
  the same shape as its parameter.
- convert to lists with .tolist().

complexity: O(hidden * (input + output)) time and space.
'''

import numpy as np
from typing import List


class Solution:
    def forward_and_backward(
        self,
        x: List[float],
        W1: List[List[float]], b1: List[float],
        W2: List[List[float]], b2: List[float],
        y_true: List[float],
    ) -> dict:
        x = np.asarray(x, dtype=np.float64)
        W1 = np.asarray(W1, dtype=np.float64)
        b1 = np.asarray(b1, dtype=np.float64)
        W2 = np.asarray(W2, dtype=np.float64)
        b2 = np.asarray(b2, dtype=np.float64)
        y = np.asarray(y_true, dtype=np.float64)

        # forward
        z1 = W1 @ x + b1
        a1 = np.maximum(0, z1)
        z2 = W2 @ a1 + b2
        loss = np.mean((z2 - y) ** 2)

        # backward
        dz2 = 2 * (z2 - y) / len(y)
        dW2 = np.outer(dz2, a1)
        db2 = dz2
        da1 = W2.T @ dz2
        dz1 = da1 * (z1 > 0)
        dW1 = np.outer(dz1, x)
        db1 = dz1

        return {
            "loss": round(float(loss), 4),
            "dW1": np.round(dW1, 4).tolist(),
            "db1": np.round(db1, 4).tolist(),
            "dW2": np.round(dW2, 4).tolist(),
            "db2": np.round(db2, 4).tolist(),
        }