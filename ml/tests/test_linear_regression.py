# test the linear regression solution
import numpy as np
import pytest

from ml.foundations.linear_regression import Solution


@pytest.fixture
def sol():
    return Solution()


def test_get_error(sol):
    assert sol.get_error([1.0, 2.0, 3.0], [1.5, 2.5, 2.0]) == 0.5


def test_get_model_prediction(sol):
    X = np.array([[1.0, 2.0], [3.0, 4.0]])
    w = np.array([0.5, 0.25])
    assert np.allclose(sol.get_model_prediction(X, w), [1.0, 2.5])