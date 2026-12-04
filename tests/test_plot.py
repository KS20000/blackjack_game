"""The optional charts: the path data behind them (no matplotlib needed) and the PNG files themselves."""
import importlib.util
import random

import pytest

import montecarlo
import plot
from conftest import make_rules


# ---------- the path data (works without matplotlib)
def test_no_paths_are_kept_unless_asked_for():
    random.seed(1)
    assert montecarlo.run(make_rules(bots=0), 1_000, pool=2_000, sessions=10)["paths"] is None


def test_kept_paths_have_the_expected_shape_for_every_betting_method():
    random.seed(1)
    res = montecarlo.run(make_rules(bots=0, starting_bankroll=5000), 2_000, pool=4_000, sessions=12, keep_paths=True)
    paths = res["paths"]
    assert paths["every"] == 20                                  # 2,000 hands / 100 points
    for key in ("flat", "spread", "half", "full"):
        assert len(paths[key]) == 12                             # one path per session
        assert all(len(p) == 101 and p[0] == 5000 for p in paths[key])


def test_paths_end_where_each_session_ends():
    random.seed(2)
    res = montecarlo.run(make_rules(bots=0), 2_000, pool=4_000, sessions=15, keep_paths=True)
    assert [p[-1] for p in res["paths"]["flat"]] == res["finals"]


def test_a_session_that_goes_broke_stays_flat_at_its_last_value():
    trace = []
    montecarlo.replay_sessions([-1.0], 200, 100, 10, 3, sign=1, trace=trace)     # only losses: broke after ~10 hands
    assert len(trace) == 3
    for path in trace:
        assert len(path) == 101 and path[0] == 100
        assert path[-1] < 10 and path[-1] == path[-2]            # stopped, then padded with the final value


def test_kelly_paths_follow_the_bankroll():
    trace = []
    random.seed(0)
    montecarlo.replay_kelly([1.0], [0.01], 100, 10_000, 2, 10, 500, trace=trace)
    assert len(trace) == 2 and all(len(p) == 101 and p[0] == 10_000 for p in trace)
    assert trace[0] == sorted(trace[0]) and trace[0][-1] > 10_000          # always winning: rises every step


def test_house_role_keeps_only_the_flat_path():
    random.seed(1)
    res = montecarlo.run(make_rules(bots=3, starting_bankroll=5000, role="house"), 1_000, pool=2_000, sessions=10, keep_paths=True)
    assert set(res["paths"]) == {"every", "flat"}


# ---------- the text helper
def test_dollar_signs_are_escaped_so_matplotlib_does_not_treat_them_as_maths():
    assert plot._t("start $1,000, bet $10") == r"start \$1,000, bet \$10"


# ---------- when matplotlib is missing
def test_missing_matplotlib_gives_a_friendly_message_instead_of_a_crash(monkeypatch, capsys):
    def boom():
        raise ImportError("no matplotlib")
    monkeypatch.setattr(plot, "_plt", boom)
    random.seed(1)
    res = montecarlo.run(make_rules(bots=0), 1_000, pool=2_000, sessions=10, keep_paths=True)
    assert montecarlo.save_charts(res, "unused") == []
    assert "requirements-plot.txt" in capsys.readouterr().out


def test_make_charts_needs_kept_paths(monkeypatch):
    monkeypatch.setattr(plot, "_plt", lambda: None)              # pretend matplotlib is there; we only test the check
    random.seed(1)
    res = montecarlo.run(make_rules(bots=0), 1_000, pool=2_000, sessions=10)
    with pytest.raises(ValueError):
        plot.make_charts(res, "unused")


# ---------- the real PNG files (skipped if matplotlib is not installed)
needs_matplotlib = pytest.mark.skipif(importlib.util.find_spec("matplotlib") is None, reason="matplotlib not installed")
PNG = b"\x89PNG\r\n\x1a\n"


def png_files(folder):
    return {f.name: f.read_bytes() for f in folder.iterdir()}


@needs_matplotlib
def test_player_run_makes_all_three_charts(tmp_path):
    random.seed(1)
    res = montecarlo.run(make_rules(bots=0), 2_000, pool=6_000, sessions=30, keep_paths=True)
    made = plot.make_charts(res, str(tmp_path / "charts"))
    assert len(made) == 3
    files = png_files(tmp_path / "charts")
    assert set(files) == {"bankroll-paths.png", "final-bankroll.png", "bet-sizing.png"}
    assert all(data.startswith(PNG) and len(data) > 10_000 for data in files.values())


@needs_matplotlib
def test_house_run_skips_the_counting_chart(tmp_path):
    random.seed(1)
    res = montecarlo.run(make_rules(bots=3, starting_bankroll=5000, role="house"), 1_000, pool=3_000, sessions=20, keep_paths=True)
    plot.make_charts(res, str(tmp_path))
    assert set(png_files(tmp_path)) == {"bankroll-paths.png", "final-bankroll.png"}


@needs_matplotlib
def test_charts_survive_a_session_set_that_is_all_broke(tmp_path):
    random.seed(1)
    res = montecarlo.run(make_rules(bots=0, starting_bankroll=10, flat_bet=10, min_bet=10), 1_000, pool=2_000,
                         sessions=20, keep_paths=True)
    assert len(plot.make_charts(res, str(tmp_path))) == 3
