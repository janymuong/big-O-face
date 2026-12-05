import numpy as np
import pytest

from ml.foundations.backprop import Solution


@pytest.fixture
def sol():
    return Solution()


def loss(x, w, b, y):
    z = np.dot(x, w) + b
    y_hat = 1 / (1 + np.exp(-z))
    return 0.5 * (y_hat - y) ** 2


def test_problem_example(sol):
    x = np.array([1.0, 2.0])
    w = np.array([0.5, 0.5])
    dw, db = sol.backward(x, w, 0.0, 1.0)
    assert np.allclose(dw, [-0.02721, -0.05442], atol=1e-5)
    assert db == pytest.approx(-0.02721, abs=1e-5)


def test_matches_numerical_gradient(sol):
    x = np.array([1.0, -2.0, 3.0])
    w = np.array([0.1, 0.2, 0.3])
    b, y, h = -0.5, 0.0, 1e-6

    dw, db = sol.backward(x, w, b, y)

    for i in range(len(w)):
        wp, wm = w.copy(), w.copy()
        wp[i] += h
        wm[i] -= h
        num = (loss(x, wp, b, y) - loss(x, wm, b, y)) / (2 * h)
        assert dw[i] == pytest.approx(num, abs=1e-4)

    num_b = (loss(x, w, b + h, y) - loss(x, w, b - h, y)) / (2 * h)
    assert db == pytest.approx(num_b, abs=1e-4)


def test_zero_gradient_when_prediction_is_exact(sol):
    # z = 0 -> y_hat = 0.5, so y_true = 0.5 gives zero error
    dw, db = sol.backward(np.array([1.0, 2.0]), np.array([0.0, 0.0]), 0.0, 0.5)
    assert np.allclose(dw, 0.0)
    assert db == 0.0


def test_saturated_sigmoid_vanishing_gradient(sol):
    # z = 100 -> y_hat ~ 1, sigmoid' ~ 0 even though the error is large
    dw, db = sol.backward(np.array([1.0]), np.array([100.0]), 0.0, 0.0)
    assert np.allclose(dw, 0.0)
    assert db == 0.0


def test_gradient_shapes_and_types(sol):
    dw, db = sol.backward(np.array([1.0, 2.0, 3.0]), np.array([0.1, 0.2, 0.3]), 0.0, 1.0)
    assert dw.shape == (3,)
    assert isinstance(db, float)
