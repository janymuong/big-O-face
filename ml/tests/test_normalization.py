# tests for laywr normalization implementation 
import numpy as np
import pytest
import torch
import torch.nn.functional as F

from ml.model.normalization import Solution


@pytest.fixture
def sol():
    return Solution()


def test_problem_example(sol):
    out = sol.forward(np.array([1.0, 2.0, 3.0]), np.ones(3), np.zeros(3))
    assert np.allclose(out, [-1.22474, 0.0, 1.22474], atol=1e-5)


def test_output_has_zero_mean_unit_std(sol):
    rng = np.random.default_rng(0)
    out = sol.forward(rng.normal(5, 3, size=64), np.ones(64), np.zeros(64))
    assert out.mean() == pytest.approx(0.0, abs=1e-4)
    assert out.std() == pytest.approx(1.0, abs=1e-3)


def test_gamma_scales_and_beta_shifts(sol):
    x = np.array([1.0, 2.0, 3.0])
    base = sol.forward(x, np.ones(3), np.zeros(3))
    out = sol.forward(x, np.full(3, 2.0), np.full(3, 0.5))
    assert np.allclose(out, 2.0 * base + 0.5, atol=1e-4)


def test_constant_input_returns_beta(sol):
    beta = np.array([0.1, 0.2, 0.3])
    out = sol.forward(np.array([5.0, 5.0, 5.0]), np.ones(3), beta)
    assert np.allclose(out, beta)
    assert not np.isnan(out).any()


def test_matches_torch_layer_norm(sol):
    rng = np.random.default_rng(1)
    x = rng.normal(size=16)
    gamma = rng.normal(size=16)
    beta = rng.normal(size=16)
    expected = F.layer_norm(
        torch.tensor(x), (16,), torch.tensor(gamma), torch.tensor(beta), eps=1e-5
    ).numpy()
    assert np.allclose(sol.forward(x, gamma, beta), expected, atol=1e-4)