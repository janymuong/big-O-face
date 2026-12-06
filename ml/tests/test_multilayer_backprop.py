import numpy as np
import pytest

from ml.foundations.multilayer_backprop import Solution


@pytest.fixture
def sol():
    return Solution()


def mse_loss(x, W1, b1, W2, b2, y):
    z1 = W1 @ x + b1
    a1 = np.maximum(0, z1)
    z2 = W2 @ a1 + b2
    return np.mean((z2 - y) ** 2)


def test_problem_example(sol):
    out = sol.forward_and_backward(
        [1.0, 2.0],
        [[1.0, 0.0], [0.0, 1.0]], [0.0, 0.0],
        [[0.5, 0.5]], [0.0],
        [1.0],
    )
    assert out["loss"] == 0.25
    assert out["dW1"] == [[0.5, 1.0], [0.5, 1.0]]
    assert out["db1"] == [0.5, 0.5]
    assert out["dW2"] == [[1.0, 2.0]]
    assert out["db2"] == [1.0]


def test_matches_numerical_gradients(sol):
    # z1 = [1.05, -0.6]: one live neuron, one dead, none near the ReLU kink
    x = np.array([1.0, -2.0, 0.5])
    W1 = np.array([[0.3, -0.2, 0.5], [-0.4, 0.1, 0.2]])
    b1 = np.array([0.1, -0.1])
    W2 = np.array([[0.5, -0.3], [0.2, 0.8]])
    b2 = np.array([0.1, -0.2])
    y = np.array([1.0, 0.5])

    out = sol.forward_and_backward(x, W1, b1, W2, b2, y)
    params = {"dW1": W1, "db1": b1, "dW2": W2, "db2": b2}
    h = 1e-6

    for name, p in params.items():
        analytic = np.array(out[name])
        numeric = np.zeros_like(p)
        for idx in np.ndindex(p.shape):
            orig = p[idx]
            p[idx] = orig + h
            lp = mse_loss(x, W1, b1, W2, b2, y)
            p[idx] = orig - h
            lm = mse_loss(x, W1, b1, W2, b2, y)
            p[idx] = orig
            numeric[idx] = (lp - lm) / (2 * h)
        assert np.allclose(analytic, numeric, atol=1e-4), name


def test_dead_relu_kills_gradient(sol):
    # second hidden neuron has z1 = -0.6, so its row of W1 and its b1 get 0
    out = sol.forward_and_backward(
        [1.0, -2.0, 0.5],
        [[0.3, -0.2, 0.5], [-0.4, 0.1, 0.2]], [0.1, -0.1],
        [[0.5, -0.3], [0.2, 0.8]], [0.1, -0.2],
        [1.0, 0.5],
    )
    assert out["dW1"][1] == [0.0, 0.0, 0.0]
    assert out["db1"][1] == 0.0
    assert any(v != 0.0 for v in out["dW1"][0])


def test_gradient_shapes(sol):
    out = sol.forward_and_backward(
        [1.0, -2.0, 0.5],
        [[0.3, -0.2, 0.5], [-0.4, 0.1, 0.2]], [0.1, -0.1],
        [[0.5, -0.3], [0.2, 0.8]], [0.1, -0.2],
        [1.0, 0.5],
    )
    assert np.array(out["dW1"]).shape == (2, 3)
    assert np.array(out["db1"]).shape == (2,)
    assert np.array(out["dW2"]).shape == (2, 2)
    assert np.array(out["db2"]).shape == (2,)