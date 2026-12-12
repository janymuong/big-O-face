# ml/tests/test_pytorch_basics.py
import pytest
import torch

from ml.foundations.pytorch_basics import Solution


@pytest.fixture
def sol():
    return Solution()


def test_reshape_example(sol):
    out = sol.reshape(torch.ones(3, 4))
    assert out.shape == (6, 2)
    assert torch.equal(out, torch.ones(6, 2))


def test_reshape_is_row_major_not_transpose(sol):
    t = torch.arange(8, dtype=torch.float32).reshape(2, 4)
    expected = torch.tensor([[0., 1.], [2., 3.], [4., 5.], [6., 7.]])
    assert torch.equal(sol.reshape(t), expected)


def test_average_example(sol):
    t = torch.tensor([[0.8088, 1.2614, -1.4371],
                      [-0.0056, -0.2050, -0.7201]])
    expected = torch.tensor([0.4016, 0.5282, -1.0786])
    assert torch.allclose(sol.average(t), expected, atol=1e-4)


def test_average_has_one_value_per_column(sol):
    assert sol.average(torch.ones(5, 3)).shape == (3,)


def test_concatenate_example(sol):
    out = sol.concatenate(torch.ones(2, 3), torch.ones(2, 2))
    assert out.shape == (2, 5)
    assert torch.equal(out, torch.ones(2, 5))


def test_concatenate_order_is_left_then_right(sol):
    out = sol.concatenate(torch.zeros(2, 3), torch.ones(2, 2))
    assert torch.equal(out[:, :3], torch.zeros(2, 3))
    assert torch.equal(out[:, 3:], torch.ones(2, 2))


def test_get_loss_example(sol):
    pred = torch.tensor([0.0, 1.0, 0.0, 1.0, 1.0])
    target = torch.tensor([1.0, 1.0, 0.0, 0.0, 0.0])
    assert sol.get_loss(pred, target).item() == pytest.approx(0.6, abs=1e-4)


def test_get_loss_zero_when_equal(sol):
    t = torch.tensor([1.0, 2.0, 3.0])
    assert sol.get_loss(t, t).item() == 0.0