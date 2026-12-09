import math

import pytest
import torch

from ml.foundations.weight_init import Solution


@pytest.fixture
def sol():
    return Solution()


def test_xavier_example(sol):
    expected = [
        [0.8237, -0.1568, -1.1646, 0.3038],
        [-0.5797, -0.7476, 0.2156, 0.4479],
        [-0.3845, -0.2156, -0.3189, 0.0973],
    ]
    out = sol.xavier_init(4, 3)
    assert torch.allclose(torch.tensor(out), torch.tensor(expected), atol=1e-4)


def test_shapes_are_fan_out_by_fan_in(sol):
    for fn in (sol.xavier_init, sol.kaiming_init):
        out = fn(5, 2)
        assert len(out) == 2 and all(len(row) == 5 for row in out)


def test_kaiming_is_scaled_xavier_for_square_layers(sol):
    # same seed, same draws, so for fan_in == fan_out the ratio is sqrt(2)/1:
    # kaiming std = sqrt(2/n), xavier std = sqrt(2/(2n)) = sqrt(1/n)
    k = torch.tensor(sol.kaiming_init(6, 6))
    x = torch.tensor(sol.xavier_init(6, 6))
    assert torch.allclose(k, x * math.sqrt(2), atol=1e-3)


def test_deterministic(sol):
    assert sol.check_activations(5, 16, 32, "kaiming") == sol.check_activations(5, 16, 32, "kaiming")


def test_output_has_one_entry_per_layer(sol):
    assert len(sol.check_activations(7, 16, 32, "xavier")) == 7


def test_random_init_explodes(sol):
    stds = sol.check_activations(10, 256, 256, "random")
    assert stds[-1] > 100 * stds[0] * 0 + 1000  # grows by orders of magnitude


def test_kaiming_stays_stable_with_relu(sol):
    stds = sol.check_activations(10, 256, 256, "kaiming")
    assert all(0.2 < s < 1.5 for s in stds)


def test_xavier_decays_with_relu(sol):
    # Xavier assumes a linear/tanh-like layer, so ReLU shrinks the signal
    x = sol.check_activations(10, 256, 256, "xavier")
    k = sol.check_activations(10, 256, 256, "kaiming")
    assert x[-1] < k[-1]


def test_unknown_init_type_raises(sol):
    with pytest.raises(ValueError):
        sol.check_activations(3, 4, 4, "orthogonal")