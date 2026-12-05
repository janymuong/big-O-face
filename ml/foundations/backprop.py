'''
backprop for a single sigmoid neuron with MSE loss.

forward:  z = w . x + b,  y_hat = sigmoid(z),  L = 0.5 * (y_hat - y)^2

chain rule, one link at a time:
    dL/dy_hat = (y_hat - y)
    dy_hat/dz = y_hat * (1 - y_hat)          (sigmoid derivative)
    dz/dw_i   = x_i
    dz/db     = 1

    delta = dL/dz = (y_hat - y) * y_hat * (1 - y_hat)
    dL/dw = delta * x        (vector)
    dL/db = delta            (scalar)

gotchas:
- Compute delta once and reuse it(every gradient is delta times something).
- The sigmoid derivative is written in terms of the output y_hat, so the
  forward value is reused and no extra exp is needed.
- The 0.5 in the loss cancels the 2 from differentiating the square.
- When |z| is large, y_hat * (1 - y_hat) is ~0 and the gradient vanishes.
  This is the saturation problem that motivated ReLU.
- Verify with a numerical gradient: (L(w+h) - L(w-h)) / 2h. See the tests.

complexity: O(n) time and space for n inputs.
'''

import numpy as np
from numpy.typing import NDArray
from typing import Tuple


class Solution:
    def backward(
        self,
        x: NDArray[np.float64],
        w: NDArray[np.float64],
        b: float,
        y_true: float,
    ) -> Tuple[NDArray[np.float64], float]:
        x = np.asarray(x, dtype=np.float64)
        w = np.asarray(w, dtype=np.float64)

        # forward
        z = np.dot(x, w) + b
        y_hat = 1 / (1 + np.exp(-z))

        # backward
        delta = (y_hat - y_true) * y_hat * (1 - y_hat)
        dL_dw = delta * x
        dL_db = delta

        return np.round(dL_dw, 5), round(float(dL_db), 5)
