"""Do the points follow PAID_RULE.md, is the evidence clean, and do the money sums add up?"""
import numpy as np
import pandas as pd
import pytest

from india_sandbox import data, market, paid


@pytest.fixture(scope="module")
def evidence():
    return paid.load()


def app(**change):
    row = {"app": "x", "downloads": 1000, "downloads_a_month": 100, "rating": 4.0, "ratings": 600,
           "days_since_update": 10, "age_days": 400, "price_inside_app": None}
    return {**row, **change}


# --- The points ----------------------------------------------------------------------------------

@pytest.mark.parametrize("month, score", [(4_999, 0), (5_000, 1), (19_999, 1), (20_000, 2), (100_000, 2), (100_001, 3)])
def test_demand_points(month, score):
    assert paid.points(pd.DataFrame([app(downloads_a_month=month)]), 0)["demand"] == score


@pytest.mark.parametrize("rating, score", [(4.5, 0), (4.4, 1), (4.2, 1), (4.1, 2), (3.8, 2), (3.7, 3), (np.nan, 3)])
def test_unhappy_points_look_at_the_biggest_app(rating, score):
    apps = pd.DataFrame([app(downloads=5000, rating=rating), app(downloads=10, rating=5.0)])
    assert paid.points(apps, 0)["unhappy"] == score


@pytest.mark.parametrize("good, score", [(0, 3), (1, 2), (2, 2), (3, 1), (4, 0), (9, 0)])
def test_supply_points(good, score):
    apps = pd.DataFrame([app(rating=4.6)] * good + [app(rating=3.0)] * 3)
    assert paid.points(apps, 0)["supply"] == score


@pytest.mark.parametrize("change", [{"rating": 4.1}, {"ratings": 499}, {"days_since_update": 275}])
def test_an_app_must_be_liked_known_and_fresh_to_count_as_good(change):
    fine = app(rating=4.2, ratings=500, days_since_update=274)
    assert paid.points(pd.DataFrame([fine]), 0)["good_apps"] == 1
    assert paid.points(pd.DataFrame([{**fine, **change}]), 0)["good_apps"] == 0


def test_one_failed_test_puts_an_idea_out():
    idea = {"tests": {"a": ["pass, with a warning", "x"], "b": ["doubtful", "x"]}}
    assert paid.failed(idea, good_apps=3) == []
    assert paid.failed(idea, good_apps=4) == ["few_good_apps"]
    assert paid.failed({"tests": {**idea["tests"], "c": ["fail", "x"]}}, good_apps=0) == ["c"]


def test_top_price_is_the_last_number_in_the_range():
    apps = pd.DataFrame({"price_inside_app": ["₹99.99 - ₹2,899", "₹550", None]})
    assert paid.top_prices(apps).tolist() == [2899, 550]


# --- The evidence --------------------------------------------------------------------------------

def test_the_rival_list_is_clean(evidence):
    info, _ = evidence
    every = pd.read_csv(data.DATA / "paid_rivals.csv")
    assert not every.duplicated(["need", "app_id"]).any()
    assert set(every["counted"]) == {"yes", "no"} and every["why"].notna().all()
    assert set(every["need"]) == {i["id"] for i in info["ideas"]}
    assert every["rating"].dropna().between(1, 5).all() and (every["downloads"] >= 0).all()  # an app can be days old
    assert (pd.to_datetime(every["first_release"].dropna()) <= pd.Timestamp(info["read_on"])).all()


def test_every_idea_answers_the_rule_and_links_its_proof(evidence):
    info, _ = evidence
    asked = {"people_already_pay", "need_comes_back", "no_free_app_does_it_all", "legal_and_honest",
             "one_person_can_build_it", "buyers_without_ads"}  # the seventh, few good apps, is counted by code
    for idea in info["ideas"]:
        assert set(idea["tests"]) == asked
        assert all(a.split(",")[0] in ("pass", "doubtful", "fail") and why for a, why in idea["tests"].values())
        assert 0 <= idea["payment_points"] <= 3 and idea["payment_why"]
        assert len(idea["links"]) >= 3 and all(link.startswith("https://") for link in idea["links"])


def test_two_people_scored_the_supply(evidence):
    info, _ = evidence
    table = pd.read_csv(data.DATA / "paid_supply_scores.csv")
    assert table.groupby("concept")["scorer"].nunique().to_dict() == {i["id"]: 2 for i in info["ideas"]}
    assert table[market.OPTIONS].isin([0, 1, 2, 3]).all().all()


# --- The money -----------------------------------------------------------------------------------

def test_the_money_adds_up(settings):
    apps = pd.DataFrame([app(downloads_a_month=1000, age_days=100), app(downloads_a_month=9e9, age_days=731)])
    out = paid.earnings(apps, 499, (0.01, 0.01), settings, n=50)
    expected = 1000 * 0.01 * 499 / 1.18 * 0.85  # the old app is not a newcomer, so it must not count
    assert out["newcomers"] == 1
    assert out["earns_low"] == pytest.approx(expected) and out["earns_high"] == pytest.approx(expected)
    assert out["downloads_needed"] / 1000 * expected == pytest.approx(paid.GOAL)
    assert out["newcomers_with_enough"] == 0


def test_the_sandbox_reacts_to_price_and_supply(crowd, settings, evidence):
    info, _ = evidence
    idea = info["ideas"][0]
    weak, strong = {idea["id"]: [[0, 0, 0, 0]]}, {idea["id"]: [[2, 2, 2, 2]]}
    cheap = paid.in_the_sandbox(crowd, {**idea, "price_year": 199}, weak, settings, n_runs=40)
    dear = paid.in_the_sandbox(crowd, {**idea, "price_year": 1999}, weak, settings, n_runs=40)
    served = paid.in_the_sandbox(crowd, {**idea, "price_year": 199}, strong, settings, n_runs=40)
    assert cheap["buyers_per_100_downloads"] > dear["buyers_per_100_downloads"] > 0
    assert cheap["left_out_people"] > served["left_out_people"] > 0
    assert cheap["allowed"] and "children" in cheap["must_do"]


def test_better_apps_never_leave_more_demand(crowd, settings, evidence):
    info, _ = evidence
    apps = market.OPTIONS.index("apps")
    before = [[0, 1, 1, 1], [0, 1, 3, 2]]
    after = paid.apps_one_better(before)
    assert [row[apps] for row in after] == [2, 3]  # 3 is the top score
    assert [row[:apps] + row[apps + 1:] for row in after] == [row[:apps] + row[apps + 1:] for row in before]
    out = paid.in_the_sandbox(crowd, info["ideas"][0], {info["ideas"][0]["id"]: before}, settings, n_runs=40)
    assert out["runs_if_apps_are_better"] <= out["runs_with_more_demand"]


def test_saved_results_come_from_the_saved_evidence(evidence):
    info, rivals = evidence
    saved = pd.read_csv(data.OUTPUT / "paid.csv", keep_default_na=False).set_index("idea")
    assert (saved["runs_if_apps_are_better"] <= saved["runs_with_more_demand"]).all()
    order = [(r["fails"] == "", r["points"]) for _, r in saved.iterrows()]
    assert order == sorted(order, reverse=True)  # ideas that pass come first, then the most points
    for idea in info["ideas"]:
        now = paid.points(rivals[rivals["need"] == idea["id"]], idea["payment_points"])
        assert saved.loc[idea["id"], "fails"] == " ".join(paid.failed(idea, now["good_apps"]))
        for key in ("points", "apps", "downloads_a_month", "good_apps", "new_in_180_days", "new_in_90_days", "apps_that_charge"):
            assert saved.loc[idea["id"], key] == now[key]
