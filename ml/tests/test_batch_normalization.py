import numpy as np
import pytest
import torch

from ml.model.batch_normalization import Solution


@pytest.fixture
def sol():
    return Solution()


@pytest.fixture
def example():
    return dict(
        x=[[1.0, 2.0, 3.0, 4.0], [5.0, 6.0, 7.0, 8.0], [9.0, 10.0, 11.0, 12.0]],
        gamma=[1.0] * 4,
        beta=[0.0] * 4,
        running_mean=[0.0] * 4,
        running_var=[1.0] * 4,
    )


def test_problem_example(sol, example):
    y, rm, rv = sol.batch_norm(**example, momentum=0.1, eps=1e-5, training=True)
    assert np.allclose(y, [[-1.2247] * 4, [0.0] * 4, [1.2247] * 4], atol=1e-4)
    assert np.allclose(rm, [0.5, 0.6, 0.7, 0.8], atol=1e-4)
    assert np.allclose(rv, [1.9667] * 4, atol=1e-4)


def test_training_normalizes_each_column(sol):
    rng = np.random.default_rng(0)
    x = rng.normal(3, 2, size=(32, 5)).tolist()
    y, _, _ = sol.batch_norm(x, [1.0] * 5, [0.0] * 5, [0.0] * 5, [1.0] * 5,
                             0.1, 1e-5, True)
    y = np.array(y)
    assert np.allclose(y.mean(axis=0), 0.0, atol=1e-3)
    assert np.allclose(y.std(axis=0), 1.0, atol=1e-2)


def test_inference_uses_running_stats_and_leaves_them_alone(sol):
    # (2 - 0) / sqrt(4 + 0) = 1
    y, rm, rv = sol.batch_norm([[2.0]], [1.0], [0.0], [0.0], [4.0],
                               0.1, 0.0, False)
    assert y == [[1.0]]
    assert rm == [0.0]
    assert rv == [4.0]


def test_momentum_one_replaces_running_stats(sol, example):
    _, rm, rv = sol.batch_norm(**example, momentum=1.0, eps=1e-5, training=True)
    assert np.allclose(rm, [5.0, 6.0, 7.0, 8.0], atol=1e-4)
    assert np.allclose(rv, [10.6667] * 4, atol=1e-4)


def test_does_not_mutate_inputs(sol, example):
    rm_before = list(example["running_mean"])
    rv_before = list(example["running_var"])
    sol.batch_norm(**example, momentum=0.1, eps=1e-5, training=True)
    assert example["running_mean"] == rm_before
    assert example["running_var"] == rv_before


def test_matches_torch_batchnorm(sol):
    rng = np.random.default_rng(2)
    x = rng.normal(size=(8, 4))
    gamma, beta = rng.normal(size=4), rng.normal(size=4)

    layer = torch.nn.BatchNorm1d(4, eps=1e-5, momentum=0.1).double()
    layer.weight.data = torch.tensor(gamma)
    layer.bias.data = torch.tensor(beta)
    layer.train()
    expected = layer(torch.tensor(x)).detach().numpy()

    y, rm, _ = sol.batch_norm(x.tolist(), gamma.tolist(), beta.tolist(),
                              [0.0] * 4, [1.0] * 4, 0.1, 1e-5, True)
    assert np.allclose(y, expected, atol=1e-3)
    assert np.allclose(rm, layer.running_mean.numpy(), atol=1e-3)