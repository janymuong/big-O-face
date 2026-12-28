# ml/tests/test_training_loop.py
import numpy as np
import pytest

from ml.foundations.training_loop import Solution


@pytest.fixture
def sol():
    return Solution()


@pytest.fixture
def data():
    X = np.array([[1.0], [2.0], [3.0]])
    y = np.array([2.0, 4.0, 6.0])
    return X, y


def test_problem_example(sol, data):
    X, y = data
    w, b = sol.train(X, y, 100, 0.1)
    assert np.allclose(w, [1.97155], atol=1e-5)
    assert b == pytest.approx(0.06468, abs=1e-5)


def test_one_step_by_hand(sol, data):
    # err = [-2, -4, -6], dw = (2/3) * (-28) = -18.667, db = (2/3) * (-12) = -8
    # w = 0.1 * 18.667 = 1.86667, b = 0.1 * 8 = 0.8
    X, y = data
    w, b = sol.train(X, y, 1, 0.1)
    assert np.allclose(w, [1.86667], atol=1e-5)
    assert b == pytest.approx(0.8, abs=1e-5)


def test_zero_epochs_returns_initial_values(sol, data):
    X, y = data
    w, b = sol.train(X, y, 0, 0.1)
    assert np.array_equal(w, [0.0])
    assert b == 0.0


def test_converges_to_true_parameters(sol, data):
    X, y = data
    w, b = sol.train(X, y, 5000, 0.1)
    assert np.allclose(w, [2.0], atol=1e-3)
    assert b == pytest.approx(0.0, abs=1e-3)


def test_matches_least_squares_on_noisy_data(sol):
    rng = np.random.default_rng(0)
    X = rng.normal(size=(50, 3))
    y = X @ np.array([1.5, -2.0, 0.5]) + 0.7 + rng.normal(scale=0.1, size=50)

    w, b = sol.train(X, y, 5000, 0.05)

    A = np.hstack([X, np.ones((50, 1))])
    expected, *_ = np.linalg.lstsq(A, y, rcond=None)
    assert np.allclose(w, expected[:3], atol=1e-3)
    assert b == pytest.approx(expected[3], abs=1e-3)


def test_inputs_not_mutated(sol, data):
    X, y = data
    X_copy, y_copy = X.copy(), y.copy()
    sol.train(X, y, 10, 0.1)
    assert np.array_equal(X, X_copy)
    assert np.array_equal(y, y_copy)


def test_loss_decreases(sol, data):
    X, y = data

    def mse(epochs):
        w, b = sol.train(X, y, epochs, 0.1)
        return np.mean((X @ w + b - y) ** 2)

    assert mse(50) < mse(5)