# ml/foundations/linear_regression.py
'''
Linear regression: forward pass, MSE, and the training loop.

Forward:  y_hat = X @ w   (one neuron, no activation)
Error:    MSE = mean((y_hat - y)^2)

Training: forward pass -> gradient -> update, repeated.

Gradient of MSE w.r.t. w_j: -2/N * dot(Y - pred, X[:, j]), or all at once
-2/N * X.T @ (Y - pred).

Update rule: w <- w - lr * grad. Same rule as gradient_descent.py, now with a
vector of weights instead of a scalar x.

Gotchas:
- Compute all gradients from one set of predictions before updating any
  weight (simultaneous update). Recomputing pred after each weight changes
  the answer.
- np.array(initial_weights, dtype=float) makes a float copy. An int list
  would break in-place -=, and mutating the caller's array is a bug.
- Don't round inside the loop; round once at the end.
- Y - pred, not pred - Y: the leading minus in the derivative already
  accounts for the sign.
- Keep weights 1D. A (m, 1) weight vector makes pred (n, 1), and
  pred - Y then broadcasts to (n, n), silently giving the wrong MSE.
- The forward-pass problem wants predictions rounded to 5 decimals; training
  needs them unrounded. This file keeps them unrounded. For the forward
  problem on NeetCode, paste np.round(X @ weights, 5) instead.
'''
import numpy as np
from numpy.typing import NDArray


class Solution:
    learning_rate = 0.01

    def get_model_prediction(self, X: NDArray[np.float64], weights: NDArray[np.float64]) -> NDArray[np.float64]:
        # X is (n, m), weights is (m,) -> (n,) predictions
        X = np.asarray(X, dtype=np.float64)
        weights = np.asarray(weights, dtype=np.float64)
        return np.squeeze(np.matmul(X, weights))

    def get_error(self, model_prediction: NDArray[np.float64], ground_truth: NDArray[np.float64]) -> float:
        pred = np.asarray(model_prediction, dtype=np.float64)
        truth = np.asarray(ground_truth, dtype=np.float64)
        return round(float(np.mean((pred - truth) ** 2)), 5)

    def get_derivative(self, model_prediction, ground_truth, N, X, desired_weight):
        '''
        Derivative of the MSE loss with respect to a single weight.
        Same as grads = -2 / N * X.T @ (Y - pred), one column at a time.
        '''
        # note that N is just len(X)
        return -2 * np.dot(ground_truth - model_prediction, X[:, desired_weight]) / N

    def train_model(
        self,
        X: NDArray[np.float64],
        Y: NDArray[np.float64],
        num_iterations: int,
        initial_weights: NDArray[np.float64],
    ) -> NDArray[np.float64]:
        X = np.asarray(X, dtype=np.float64)
        Y = np.asarray(Y, dtype=np.float64)
        weights = np.array(initial_weights, dtype=np.float64)  # copy, don't mutate input
        N = len(X)

        for _ in range(num_iterations):
            pred = self.get_model_prediction(X, weights)
            # compute every gradient from the same predictions, then update
            grads = np.array([
                self.get_derivative(pred, Y, N, X, j) for j in range(len(weights))
            ])
            weights -= self.learning_rate * grads

        return np.round(weights, 5)


if __name__ == "__main__":
    sol = Solution()

    # --- forward pass / error ---
    assert sol.get_error([1.0, 2.0, 3.0], [1.5, 2.5, 2.0]) == 0.5

    X2 = np.array([[1.0, 2.0], [3.0, 4.0]])
    w2 = np.array([0.5, 0.25])
    assert np.allclose(sol.get_model_prediction(X2, w2), [1.0, 2.5])

    # --- training ---
    X = np.array([[1, 2, 3], [1, 1, 1]], dtype=np.float64)
    Y = np.array([6, 3], dtype=np.float64)
    w0 = np.array([0.2, 0.1, 0.6])

    # one step by hand: pred=[2.2, 0.9], grads=[-5.9, -9.7, -13.5]
    assert np.allclose(sol.train_model(X, Y, 1, w0), [0.259, 0.197, 0.735])

    # the problem's example (10 steps)
    assert np.allclose(sol.train_model(X, Y, 10, w0), [0.50678, 0.59057, 1.27435])

    # per-weight derivative matches the vectorized form
    pred = sol.get_model_prediction(X, w0)
    per_weight = np.array([sol.get_derivative(pred, Y, len(X), X, j) for j in range(3)])
    assert np.allclose(per_weight, -2 / len(X) * X.T @ (Y - pred))

    # input weights are not mutated
    w_copy = w0.copy()
    sol.train_model(X, Y, 10, w0)
    assert np.array_equal(w0, w_copy)

    # loss goes down with more iterations
    e1 = sol.get_error(sol.get_model_prediction(X, sol.train_model(X, Y, 1, w0)), Y)
    e50 = sol.get_error(sol.get_model_prediction(X, sol.train_model(X, Y, 50, w0)), Y)
    assert e50 < e1

    print(f"ML :)")