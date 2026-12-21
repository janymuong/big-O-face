import numpy as np
import pytest
import torch

from ml.model.rms_normalization import Solution


@pytest.fixture
def sol():
    return Solution()


def test_problem_example(sol):
    out = sol.rms_norm([1.0, 2.0, 3.0], [1.0, 1.0, 1.0], 1e-5)
    assert np.allclose(out, [0.4629, 0.9258, 1.3887], atol=1e-4)


def test_gamma_scales_per_feature(sol):
    base = sol.rms_norm([1.0, 2.0, 3.0], [1.0, 1.0, 1.0], 1e-5)
    out = sol.rms_norm([1.0, 2.0, 3.0], [2.0, 0.5, 1.0], 1e-5)
    assert np.allclose(out, np.array(base) * [2.0, 0.5, 1.0], atol=1e-3)


def test_output_has_unit_rms(sol):
    rng = np.random.default_rng(0)
    out = np.array(sol.rms_norm(rng.normal(3, 2, size=64).tolist(), [1.0] * 64, 1e-5))
    assert np.sqrt(np.mean(out ** 2)) == pytest.approx(1.0, abs=1e-3)


def test_does_not_center_the_input(sol):
    # constant positive input stays positive (LayerNorm would give all zeros)
    out = sol.rms_norm([5.0, 5.0, 5.0], [1.0, 1.0, 1.0], 1e-5)
    assert np.allclose(out, [1.0, 1.0, 1.0], atol=1e-3)


def test_zero_input_is_zero_not_nan(sol):
    out = sol.rms_norm([0.0, 0.0, 0.0], [1.0, 1.0, 1.0], 1e-5)
    assert out == [0.0, 0.0, 0.0]


def test_scale_invariant(sol):
    # multiplying x by a constant leaves the output unchanged (up to eps)
    a = sol.rms_norm([1.0, 2.0, 3.0], [1.0] * 3, 1e-8)
    b = sol.rms_norm([10.0, 20.0, 30.0], [1.0] * 3, 1e-8)
    assert np.allclose(a, b, atol=1e-3)


def test_matches_torch_rms_norm(sol):
    rng = np.random.default_rng(1)
    x = rng.normal(size=16)
    gamma = rng.normal(size=16)
    expected = torch.nn.functional.rms_norm(
        torch.tensor(x), (16,), torch.tensor(gamma), eps=1e-5
    ).numpy()
    assert np.allclose(sol.rms_norm(x.tolist(), gamma.tolist(), 1e-5), expected, atol=1e-3)