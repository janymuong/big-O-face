import pytest
import torch
import torch.nn as nn

from ml.foundations.dead_relu_detector import Solution


@pytest.fixture
def sol():
    return Solution()


# --- detect_dead_neurons, hand-computed ---

def test_dead_fraction_by_hand(sol):
    # pre-activation = [[1, -2], [3, -4]]: neuron 1 is <= 0 for both samples
    layer = nn.Linear(2, 2)
    with torch.no_grad():
        layer.weight.copy_(torch.tensor([[1.0, 0.0], [0.0, -1.0]]))
        layer.bias.zero_()
    model = nn.Sequential(layer, nn.ReLU())
    x = torch.tensor([[1.0, 2.0], [3.0, 4.0]])

    assert sol.detect_dead_neurons(model, x) == [0.5]


def test_neuron_firing_for_one_sample_is_alive(sol):
    # pre-activation = [[1, -2], [-3, 4]]: both neurons fire once
    layer = nn.Linear(2, 2)
    with torch.no_grad():
        layer.weight.copy_(torch.tensor([[1.0, 0.0], [0.0, 1.0]]))
        layer.bias.zero_()
    model = nn.Sequential(layer, nn.ReLU())
    x = torch.tensor([[1.0, -2.0], [-3.0, 4.0]])

    assert sol.detect_dead_neurons(model, x) == [0.0]


def test_one_fraction_per_relu_and_none_without_relu(sol):
    x = torch.randn(8, 4)
    two = nn.Sequential(nn.Linear(4, 4), nn.ReLU(), nn.Linear(4, 4), nn.ReLU())
    none = nn.Sequential(nn.Linear(4, 4), nn.Linear(4, 4))
    assert len(sol.detect_dead_neurons(two, x)) == 2
    assert sol.detect_dead_neurons(none, x) == []


def test_works_with_inplace_relu(sol):
    layer = nn.Linear(2, 2)
    with torch.no_grad():
        layer.weight.copy_(torch.tensor([[1.0, 0.0], [0.0, -1.0]]))
        layer.bias.zero_()
    model = nn.Sequential(layer, nn.ReLU(inplace=True))
    x = torch.tensor([[1.0, 2.0], [3.0, 4.0]])
    assert sol.detect_dead_neurons(model, x) == [0.5]


def test_hooks_are_removed_and_no_grads_created(sol):
    model = nn.Sequential(nn.Linear(4, 4), nn.ReLU())
    x = torch.randn(8, 4)
    sol.detect_dead_neurons(model, x)
    assert all(len(m._forward_hooks) == 0 for m in model.modules())
    assert all(p.grad is None for p in model.parameters())
    assert sol.detect_dead_neurons(model, x) == sol.detect_dead_neurons(model, x)


# --- suggest_fix, synthetic fractions ---

def test_problem_examples(sol):
    assert sol.suggest_fix([0.0, 0.0312, 0.0156]) == "healthy"
    assert sol.suggest_fix([0.5312, 0.8828, 0.9688]) == "use_leaky_relu"


def test_severe_death_in_any_layer(sol):
    assert sol.suggest_fix([0.0, 0.6, 0.0]) == "use_leaky_relu"


def test_first_layer_over_30_percent(sol):
    assert sol.suggest_fix([0.4, 0.45]) == "reinitialize"


def test_rising_profile_suggests_lower_learning_rate(sol):
    assert sol.suggest_fix([0.0, 0.05, 0.2]) == "reduce_learning_rate"


def test_rising_but_small_is_healthy(sol):
    assert sol.suggest_fix([0.0, 0.05, 0.08]) == "healthy"


def test_tie_breaks_strict_increase(sol):
    assert sol.suggest_fix([0.0, 0.2, 0.2]) == "healthy"


def test_not_monotone_falls_through_to_healthy(sol):
    # max is above 0.1 but no critical pattern matches
    assert sol.suggest_fix([0.2, 0.1, 0.15]) == "healthy"


def test_empty_list_is_healthy(sol):
    assert sol.suggest_fix([]) == "healthy"


def test_thresholds_are_strict(sol):
    assert sol.suggest_fix([0.5]) == "reinitialize"   # 0.5 is not > 0.5, 0.5 > 0.3
    assert sol.suggest_fix([0.3, 0.3]) == "healthy"   # 0.3 is not > 0.3, not increasing


def test_priority_severe_beats_first_layer(sol):
    assert sol.suggest_fix([0.4, 0.9]) == "use_leaky_relu"


def test_priority_first_layer_beats_rising_profile(sol):
    assert sol.suggest_fix([0.35, 0.4, 0.45]) == "reinitialize"


# --- real networks ---

def build(first_bias=None):
    torch.manual_seed(0)
    model = nn.Sequential(
        nn.Linear(32, 128), nn.ReLU(),
        nn.Linear(128, 128), nn.ReLU(),
        nn.Linear(128, 64), nn.ReLU(),
        nn.Linear(64, 16),
    )
    for m in model:
        if isinstance(m, nn.Linear):
            nn.init.kaiming_normal_(m.weight, nonlinearity="relu")
            nn.init.zeros_(m.bias)
    if first_bias is not None:
        with torch.no_grad():
            model[0].bias.fill_(first_bias)
    return model, torch.randn(256, 32)


def test_kaiming_network_is_healthy(sol):
    model, x = build()
    dead = sol.detect_dead_neurons(model, x)
    assert len(dead) == 3
    assert max(dead) < 0.1
    assert sol.suggest_fix(dead) == "healthy"


def test_very_negative_bias_kills_first_layer(sol):
    model, x = build(first_bias=-100.0)
    dead = sol.detect_dead_neurons(model, x)
    assert dead[0] == 1.0
    assert sol.suggest_fix(dead) == "use_leaky_relu"