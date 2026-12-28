'''
Training loop: gradient descent for y_hat = X @ w + b with MSE loss.

Each epoch:
    y_hat = X @ w + b
    err   = y_hat - y
    dw    = (2/n) * X.T @ err
    db    = (2/n) * sum(err)
    w    -= lr * dw
    b    -= lr * db

same loop as linear_regression_train.py
[with a bias term and the gradient written in vectorized form]. 

forward -> loss gradient -> update is the
shape of every training loop, including the one that trains GPT.

Gotchas:
- Start from w = zeros, b = 0, as the problem says. Use float zeros, since an
  int array would break the in-place -=.
- Keep y 1D, shape (n,). X @ w is (n,), so err is (n,). If y were (n, 1) the
  subtraction would broadcast to (n, n) and silently give wrong gradients.
- err = y_hat - y, not y - y_hat. The leading 2/n already matches that sign.
  Flip it and the model climbs the loss instead of descending.
- Update w and b only after both gradients are computed, from the same err.
- Too large an lr diverges. The step is stable only while lr * (largest
  eigenvalue of the loss curvature) < 2. Here that eigenvalue is ~11, so
  lr = 0.1 is close to the edge.

Complexity: O(epochs * n * m) time, O(m) extra space.
'''

from typing import Tuple

import numpy as np
from numpy.typing import NDArray


class Solution:
    def train(
        self,
        X: NDArray[np.float64],
        y: NDArray[np.float64],
        epochs: int,
        lr: float,
    ) -> Tuple[NDArray[np.float64], float]:
        X = np.asarray(X, dtype=np.float64)
        y = np.asarray(y, dtype=np.float64)
        n, m = X.shape

        w = np.zeros(m)
        b = 0.0

        for _ in range(epochs):
            err = X @ w + b - y
            dw = (2 / n) * (X.T @ err)
            db = (2 / n) * np.sum(err)
            w -= lr * dw
            b -= lr * db

        return np.round(w, 5), round(float(b), 5)