import pytest
import torch
import torch.nn as nn

from ml.foundations.digit_classifier import Solution


@pytest.fixture
def model():
    return Solution()


def test_output_shape(model):
    for batch in (1, 4, 32):
        assert model(torch.rand(batch, 784)).shape == (batch, 10)


def test_outputs_are_sigmoid_range_and_rounded(model):
    out = model(torch.rand(8, 784) * 255)
    assert ((out >= 0) & (out <= 1)).all()
    assert torch.equal(out, torch.round(out, decimals=4))


def test_architecture(model):
    kinds = [type(m) for m in model.children()]
    assert kinds == [nn.Linear, nn.ReLU, nn.Dropout, nn.Linear, nn.Sigmoid]
    assert (model.fc1.in_features, model.fc1.out_features) == (784, 512)
    assert (model.fc2.in_features, model.fc2.out_features) == (512, 10)
    assert model.dropout.p == 0.2


def test_parameter_count(model):
    assert sum(p.numel() for p in model.parameters()) == 407_050


def test_same_seed_gives_same_weights():
    a, b = Solution(), Solution()
    for pa, pb in zip(a.parameters(), b.parameters()):
        assert torch.equal(pa, pb)


def test_eval_mode_is_deterministic(model):
    model.eval()
    x = torch.rand(4, 784)
    assert torch.equal(model(x), model(x))


def test_dropout_changes_output_only_in_train_mode(model):
    x = torch.rand(4, 784)
    model.train()
    train_out = model(x)
    model.eval()
    eval_out = model(x)
    assert not torch.equal(train_out, eval_out)


def test_accepts_int_pixels(model):
    out = model(torch.randint(0, 256, (2, 784)))
    assert out.shape == (2, 10)


def test_gradients_flow_to_all_parameters():
    model = Solution()
    model(torch.rand(4, 784)).sum().backward()
    assert all(p.grad is not None for p in model.parameters())