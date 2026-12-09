"""The website's bridge to the engine (web/web_api.py), run in normal Python."""
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "web"))
import web_api  # noqa: E402


def test_info_lists_every_rule_default():
    info = json.loads(web_api.call("info", "{}"))
    assert info["rules"]["decks"] == 6
    assert info["python"]


def test_quick_montecarlo_applies_rule_changes():
    res = json.loads(web_api.call("quick_montecarlo", json.dumps(
        {"hands": 1000, "pool": 10000, "seed": 1, "changes": {"decks": 2, "surrender": "late"}})))
    assert res["pool"] == 10000 and res["hands"] == 1000
    assert set(res["pct"]) == {"5", "25", "50", "75", "95"}


def test_bad_rule_is_rejected():
    with pytest.raises(ValueError, match="decks"):
        web_api.call("quick_montecarlo", json.dumps({"changes": {"decks": 99}}))


@pytest.mark.parametrize("fn", ["call", "_rules", "json", "nope"])
def test_only_public_functions_can_be_called(fn):
    with pytest.raises(ValueError, match="Unknown function"):
        web_api.call(fn, "{}")
