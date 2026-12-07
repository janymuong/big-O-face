import numpy as np
import pytest

from ml.foundations.mlp import Solution


@pytest.fixture
def sol():
    return Solution()


def test_problem_example(sol):
    x = [1.0, 2.0]
    weights = [[[0.1, 0.2], [0.3, 0.4]], [[0.5], [0.6]]]
    biases = [[0.1, 0.1], [0.0]]
    assert np.allclose(sol.forward(x, weights, biases), [1.06])


def test_single_layer_has_no_relu(sol):
    # one layer is the output layer, so negatives must survive
    out = sol.forward([1.0, 1.0], [[[-1.0], [-2.0]]], [[0.0]])
    assert np.allclose(out, [-3.0])


def test_relu_applied_to_hidden_layer(sol):
    # hidden pre-activation is [-1, 2], ReLU makes it [0, 2], output = 2 * 1
    out = sol.forward([1.0], [[[-1.0, 2.0]], [[1.0], [1.0]]], [[0.0, 0.0], [0.0]])
    assert np.allclose(out, [2.0])


def test_output_shape(sol):
    weights = [np.ones((3, 4)), np.ones((4, 2))]
    biases = [np.zeros(4), np.zeros(2)]
    out = sol.forward(np.ones(3), weights, biases)
    assert out.shape == (2,)


def test_matches_manual_matmul(sol):
    rng = np.random.default_rng(0)
    x = rng.normal(size=4)
    W1, b1 = rng.normal(size=(4, 5)), rng.normal(size=5)
    W2, b2 = rng.normal(size=(5, 3)), rng.normal(size=3)
    expected = np.maximum(0, x @ W1 + b1) @ W2 + b2
    assert np.allclose(sol.forward(x, [W1, W2], [b1, b2]), expected, atol=1e-5)