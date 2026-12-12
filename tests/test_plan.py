"""Data checks that need no API keys. Run: uv run python -m pytest"""

from itertools import product

import pytest

from deviate.app import BUSINESSES, DATA, PLACES, build_plan


@pytest.mark.parametrize("business,place", product(BUSINESSES, PLACES))
def test_every_plan_is_complete(business, place):
    steps = build_plan(business, place)["steps"]
    phases = [s["phase"] for s in steps]
    assert steps[0]["id"] == "advisor" and steps[-1]["id"] == "open"
    assert "Get licensed" in phases
    assert phases == sorted(phases, key=list(dict.fromkeys(s["phase"] for s in DATA["steps"])).index)


def test_every_step_names_an_office_fee_and_source():
    ids = [s["id"] for s in DATA["steps"]]
    assert len(ids) == len(set(ids))
    for s in DATA["steps"]:
        assert s["office"]["name"] and s["fee"]["label"], s["id"]
        assert s["sources"] or s["id"] == "open", s["id"]
        assert (s["fee"]["min"] is None) == (s["fee"]["max"] is None), s["id"]
        assert all(h in DATA["providers"] for h in s["help"]), s["id"]
