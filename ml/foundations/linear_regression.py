# ml/foundations/linear_regression.py
'''
Linear regression, forward pass: y_hat = X @ w, error = MSE.

- X is (n, m): n samples, m features. weights is (m,). X @ w gives (n,),
  one prediction per sample. It's a single neuron with no activation.
- MSE = mean((y_hat - y)^2). Squaring penalizes large errors more than small
  ones and makes the loss smooth, so it has a clean gradient (next problem).
- The problem describes inputs as lists, so wrap with np.asarray to be safe.
  A plain Python list @ list would fail.
- Round once at the end, to 5 decimals.

complexity: O(n * m) for the forward pass, O(n) for MSE.
'''
import numpy as np
from numpy.typing import NDArray


class Solution:
    '''forward pass: y_hat = X @ w, error = MSE
    '''
    def get_model_prediction(self, X: NDArray[np.float64], weights: NDArray[np.float64]) -> NDArray[np.float64]:
        # X is (n, m), weights is (m,) -> (n,) predictions
        X = np.asarray(X, dtype=np.float64)
        weights = np.asarray(weights, dtype=np.float64)
        return np.round(X @ weights, 5)

    def get_error(self, model_prediction: NDArray[np.float64], ground_truth: NDArray[np.float64]) -> float:
        pred = np.asarray(model_prediction, dtype=np.float64)
        truth = np.asarray(ground_truth, dtype=np.float64)
        return round(float(np.mean((pred - truth) ** 2)), 5)


sol = Solution()
# computed and confirmed by hand: 
# ((1-1.5)^2 + (2-2.5)^2 + (3-2)^2)/3 = (0.25 + 0.25 + 1)/3 = 1.5/3 = 0.5
assert sol.get_error([1.0, 2.0, 3.0], [1.5, 2.5, 2.0]) == 0.5

X = np.array([[1.0, 2.0], [3.0, 4.0]])
w = np.array([0.5, 0.25])
print(sol.get_model_prediction(X, w))  # [1. 2.5]
