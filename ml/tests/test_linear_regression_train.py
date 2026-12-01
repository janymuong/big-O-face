# ml/tests/test_linear_regression_train.py
import numpy as np
import pytest

from ml.foundations.linear_regression_train import Solution


@pytest.fixture
def sol():
    return Solution()


@pytest.fixture
def data():
    X = np.array([[1, 2, 3], [1, 1, 1]], dtype=np.float64)
    Y = np.array([6, 3], dtype=np.float64)
    w0 = np.array([0.2, 0.1, 0.6])
    return X, Y, w0


def test_one_step_by_hand(sol, data):
    # pred=[2.2, 0.9], grads=[-5.9, -9.7, -13.5]
    X, Y, w0 = data
    assert np.allclose(sol.train_model(X, Y, 1, w0), [0.259, 0.197, 0.735])


def test_problem_example(sol, data):
    X, Y, w0 = data
    assert np.allclose(sol.train_model(X, Y, 10, w0), [0.50678, 0.59057, 1.27435])


def test_derivative_matches_vectorized(sol, data):
    X, Y, w0 = data
    pred = sol.get_model_prediction(X, w0)
    per_weight = np.array([sol.get_derivative(pred, Y, len(X), X, j) for j in range(3)])
    assert np.allclose(per_weight, -2 / len(X) * X.T @ (Y - pred))


def test_input_weights_not_mutated(sol, data):
    X, Y, w0 = data
    w_copy = w0.copy()
    sol.train_model(X, Y, 10, w0)
    assert np.array_equal(w0, w_copy)


def test_loss_decreases(sol, data):
    X, Y, w0 = data
    e1 = sol.get_error(sol.get_model_prediction(X, sol.train_model(X, Y, 1, w0)), Y)
    e50 = sol.get_error(sol.get_model_prediction(X, sol.train_model(X, Y, 50, w0)), Y)
    assert e50 < e1