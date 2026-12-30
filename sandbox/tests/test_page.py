"""The map page must show the same numbers as the result tables in output/."""
import json

import pandas as pd
import pytest

from india_sandbox import data

PAGE = data.DATA.parent / "explorer" / "data.js"


@pytest.fixture(scope="module")
def page():
    text = PAGE.read_text(encoding="utf-8")
    return json.loads(text[text.index("{"):text.rindex("}") + 1])


@pytest.fixture(scope="module")
def ideas():
    return pd.read_csv(data.OUTPUT / "ideas.csv").set_index("idea")


def test_page_and_tables_come_from_the_same_run(page, ideas):
    assert [i["id"] for i in page["ideas"]] == list(ideas.index)
    for i in page["ideas"]:
        row = ideas.loc[i["id"]]
        assert i["passes"] == row["passes_all"]
        assert i["left"][1] == pytest.approx(100 * row["unserved_share"], abs=0.001)
        assert i["earned"][1] == pytest.approx(row["earned_per_100"], abs=0.0001)
        assert i["people"]["not_served"] == row["not_served"] == sum(i["left_count_by_state"])


def test_every_state_is_on_the_map_with_twelve_people(page):
    names = [s["name"] for s in page["states"]]
    assert len(names) == 36 and set(names) == set(page["map"]["states"])
    for number in range(36):
        assert sum(p["state"] == number for p in page["people"]) == 12
    assert all(len(p["choice"]) == len(page["ideas"]) for p in page["people"])


def test_page_shows_what_was_found_after_the_results(page):
    found = data.load_json("later_research.json")["ideas"]
    assert {i["id"]: i["later"] for i in page["ideas"] if i["later"]} == found


def test_each_idea_has_its_ads_rules_and_evidence(page):
    rules = {r["id"] for r in page["rules"]}
    for i in page["ideas"]:
        assert len(i["ads"]) == 12 and len(i["messages"]) == 3
        assert i["evidence"] and set(i["must_do"]) <= rules
