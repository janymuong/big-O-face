import pytest
import torch
import torch.nn as nn

from ml.foundations.training_diagnostics import Solution


@pytest.fixture
def sol():
    return Solution()


# --- hand-computed stats ---

def test_activation_stats_by_hand(sol):
    # out = x @ W.T = [[1, -2], [3, -4]]
    layer = nn.Linear(2, 2)
    with torch.no_grad():
        layer.weight.copy_(torch.tensor([[1.0, 0.0], [0.0, -1.0]]))
        layer.bias.zero_()
    x = torch.tensor([[1.0, 2.0], [3.0, 4.0]])

    (s,) = sol.compute_activation_stats(layer, x)

    assert s["mean"] == pytest.approx(-0.5, abs=1e-4)
    assert s["std"] == pytest.approx(3.1091, abs=1e-4)   # sqrt(29 / 3)
    assert s["dead_fraction"] == pytest.approx(0.5)       # neuron 1 is always <= 0


def test_gradient_stats_by_hand(sol):
    # out = [1, 2], err = [1, 2], dW = (2/2) * sum(err_i * x_i) = [1, 4]
    layer = nn.Linear(2, 1)
    with torch.no_grad():
        layer.weight.copy_(torch.tensor([[1.0, 1.0]]))
        layer.bias.zero_()
    x = torch.tensor([[1.0, 0.0], [0.0, 2.0]])
    y = torch.zeros(2, 1)

    (s,) = sol.compute_gradient_stats(layer, x, y)

    assert s["mean"] == pytest.approx(2.5, abs=1e-4)
    assert s["std"] == pytest.approx(2.1213, abs=1e-4)    # sqrt(4.5)
    assert s["norm"] == pytest.approx(4.1231, abs=1e-4)   # sqrt(17)


# --- diagnose, synthetic stats ---

def act(std=1.0, dead=0.0):
    return {"mean": 0.0, "std": std, "dead_fraction": dead}


def grad(norm=1.0):
    return {"mean": 0.0, "std": 0.1, "norm": norm}


def test_diagnose_healthy(sol):
    assert sol.diagnose([act(), act()], [grad(), grad()]) == "healthy"


def test_diagnose_dead_neurons(sol):
    assert sol.diagnose([act(), act(dead=0.6)], [grad()]) == "dead_neurons"


def test_diagnose_exploding_gradient_norm(sol):
    assert sol.diagnose([act()], [grad(1001.0)]) == "exploding_gradients"


def test_diagnose_vanishing_last_layer_norm(sol):
    assert sol.diagnose([act()], [grad(1.0), grad(1e-6)]) == "vanishing_gradients"


def test_vanishing_gradient_check_only_uses_last_layer(sol):
    assert sol.diagnose([act()], [grad(1e-6), grad(1.0)]) == "healthy"


def test_diagnose_small_activation_std(sol):
    assert sol.diagnose([act(std=0.05)], [grad()]) == "vanishing_gradients"


def test_diagnose_large_activation_std(sol):
    assert sol.diagnose([act(std=20.0)], [grad()]) == "exploding_gradients"


def test_small_std_is_checked_before_large_std(sol):
    assert sol.diagnose([act(std=0.05), act(std=20.0)], [grad()]) == "vanishing_gradients"


def test_dead_neurons_take_priority_over_exploding(sol):
    assert sol.diagnose([act(dead=0.6)], [grad(5000.0)]) == "dead_neurons"


def test_exploding_takes_priority_over_vanishing(sol):
    assert sol.diagnose([act()], [grad(5000.0), grad(1e-6)]) == "exploding_gradients"


def test_thresholds_are_strict(sol):
    acts = [act(std=0.1, dead=0.5), act(std=10.0)]
    grads = [grad(1000.0), grad(1e-5)]
    assert sol.diagnose(acts, grads) == "healthy"


# --- real networks ---

def build(init):
    torch.manual_seed(0)
    model = nn.Sequential(
        nn.Linear(32, 64), nn.ReLU(),
        nn.Linear(64, 64), nn.ReLU(),
        nn.Linear(64, 16),
    )
    for m in model:
        if isinstance(m, nn.Linear):
            init(m)
            nn.init.zeros_(m.bias)
    x = torch.randn(128, 32)
    y = torch.randn(128, 16)
    return model, x, y


def kaiming(m):
    nn.init.kaiming_normal_(m.weight, nonlinearity="relu")


def run(sol, model, x, y):
    a = sol.compute_activation_stats(model, x)
    g = sol.compute_gradient_stats(model, x, y)
    return a, g, sol.diagnose(a, g)


def test_healthy_network(sol):
    a, g, verdict = run(sol, *build(kaiming))
    assert len(a) == 3 and len(g) == 3
    assert all(0.5 < s["std"] < 3.0 for s in a)       # ~1.41, variance preserved
    assert all(s["dead_fraction"] < 0.1 for s in a)
    assert verdict == "healthy"


def test_huge_init_explodes(sol):
    a, g, verdict = run(sol, *build(lambda m: nn.init.normal_(m.weight, 0.0, 10.0)))
    assert a[0]["std"] > 10.0                          # ~56
    assert verdict == "exploding_gradients"


def test_dead_first_layer(sol):
    model, x, y = build(kaiming)
    with torch.no_grad():
        model[0].bias.fill_(-100.0)                    # layer 0 output always <= 0
    a, g, verdict = run(sol, model, x, y)
    assert a[0]["dead_fraction"] == 1.0
    assert verdict == "dead_neurons"


def test_tiny_init_vanishes(sol):
    a, g, verdict = run(sol, *build(lambda m: nn.init.normal_(m.weight, 0.0, 1e-3)))
    assert a[0]["std"] < 0.1
    assert verdict == "vanishing_gradients"


def test_one_entry_per_linear_and_no_grads_left_by_activation_stats(sol):
    model, x, _ = build(kaiming)
    stats = sol.compute_activation_stats(model, x)
    assert len(stats) == 3
    assert set(stats[0]) == {"mean", "std", "dead_fraction"}
    assert all(p.grad is None for p in model.parameters())


def test_gradient_stats_do_not_accumulate_across_calls(sol):
    model, x, y = build(kaiming)
    first = sol.compute_gradient_stats(model, x, y)
    second = sol.compute_gradient_stats(model, x, y)
    assert first == second
