'''
Tests for the neuron implementation.
'''
import numpy as np
import pytest

from ml.foundations.neuron import Solution


@pytest.fixture
def sol():
    return Solution()


def test_sigmoid_example(sol):
    x = np.array([1.0, 2.0])
    w = np.array([0.5, 0.5])
    assert sol.forward(x, w, 0.0, "sigmoid") == 0.81757


def test_relu_example(sol):
    x = np.array([1.0, -2.0, 3.0])
    w = np.array([0.1, 0.2, 0.3])
    assert sol.forward(x, w, -0.5, "relu") == 0.1


def test_relu_clips_negative_to_zero(sol):
    x = np.array([1.0, 1.0])
    w = np.array([-1.0, -1.0])
    assert sol.forward(x, w, 0.0, "relu") == 0.0


def test_sigmoid_of_zero_is_half(sol):
    x = np.array([0.0, 0.0])
    w = np.array([1.0, 1.0])
    assert sol.forward(x, w, 0.0, "sigmoid") == 0.5


def test_returns_python_float(sol):
    out = sol.forward(np.array([1.0]), np.array([1.0]), 0.0, "relu")
    assert isinstance(out, float)


def test_unknown_activation_raises(sol):
    with pytest.raises(ValueError):
        sol.forward(np.array([1.0]), np.array([1.0]), 0.0, "tanh")