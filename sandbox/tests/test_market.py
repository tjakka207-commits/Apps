"""Do people react in ways that make sense, and do the rules work?"""
import re

import numpy as np
import pandas as pd
import pytest

from india_sandbox import data, market, policy, run, runs

SCORES = [1, 1, 1, 2]
SHARES = [0.01, 0.1, 0.3, 0.6]  # share served at scores 0, 1, 2 and 3


# --- The law -----------------------------------------------------------------------------------

@pytest.mark.parametrize("tag", ["real_money_game", "gives_loans", "stores_aadhaar", "gives_medical_advice"])
def test_banned_ideas_are_blocked(tag):
    allowed, blocked, _ = policy.check({"tags": [tag]})
    assert not allowed and blocked


def test_an_ordinary_app_is_allowed_but_has_duties(ideas):
    allowed, blocked, must_do = policy.check(ideas["kaagaz_saathi"])
    assert allowed and not blocked
    assert {"privacy", "government_info", "store_payment", "login"} <= {r["id"] for r in must_do}


# --- People's choices --------------------------------------------------------------------------

def test_better_supply_leaves_fewer_people_out(crowd):
    left = [market.left_out(crowd.cover_by_state("x", [0, 0, s, 0], SHARES)[:, crowd.state], crowd.access).mean()
            for s in range(4)]
    assert left == sorted(left, reverse=True) and left[0] > left[3]


def test_whatsapp_services_help_only_the_states_that_have_them(crowd):
    cover = crowd.cover_by_state("kaagaz_saathi", [1, 1, 1, 1], SHARES)[0]
    names = crowd.state_names
    assert cover[names.index("Andhra Pradesh")] > cover[names.index("Telangana")] > cover[names.index("Bihar")]


def test_higher_price_means_fewer_buyers():
    chances = [market.pay_chance(np.array([150.0]), p, np.array([1.0]), np.array([True]), 0.05, 2)[0]
               for p in (49, 99, 199, 499)]
    assert chances == sorted(chances, reverse=True)
    assert chances[0] <= 0.05


def test_decisions_follow_the_profile(crowd, people, ideas, settings):
    idea = ideas["order_likho"]
    cover = market.middle_cover(crowd, idea, [SCORES], settings)
    outcome, served_by = market.decide(crowd, idea, cover, settings, np.random.default_rng(1), 199)
    owners = (people["work"] == "small business owner").to_numpy()
    assert (outcome[~owners] == 0).all()                      # only business owners have this need
    assert people["own_smartphone"].to_numpy()[outcome >= 3].all()
    assert (served_by[outcome == 1] >= 0).all() and (served_by[outcome != 1] == -1).all()
    need = crowd.w[outcome > 0].sum() / crowd.w[owners].sum()
    assert abs(need - market.middle(idea["need_share"])) < 0.02


def test_personal_decisions_agree_with_the_repeated_runs(crowd, ideas, settings):
    """Two separate routes to the same number: one million choices, and the fast formula."""
    idea = ideas["renewal_reminder"]
    cover = market.middle_cover(crowd, idea, [SCORES, [2, 1, 1, 1]], settings)
    outcome, _ = market.decide(crowd, idea, cover, settings, np.random.default_rng(2), 99)
    phone = crowd.phone & (outcome > 0)
    by_choice = crowd.w[phone & (outcome != 1)].sum() / crowd.w[phone].sum()
    who = market.match(crowd.people, idea["who"]) & crowd.phone
    by_formula = np.average(market.left_out(cover[:, crowd.state], crowd.access)[who], weights=crowd.w[who])
    assert abs(by_choice - by_formula) < 0.02


def test_ads_only_work_on_people_who_understand_them(crowd, ideas, settings):
    idea = ideas["kaagaz_saathi"]
    cover = market.middle_cover(crowd, idea, [SCORES], settings)
    ads = pd.DataFrame(market.try_ads(crowd, idea, cover, settings, 99))
    assert len(ads) == 12
    by_format = ads.groupby("format")["understood_by"].first()
    assert by_format["English text"] < by_format["State-language text"] <= by_format["State-language video"]


# --- Repeated runs -----------------------------------------------------------------------------

def test_repeated_runs_are_repeatable_and_sensible(crowd, ideas, settings):
    some = [ideas["shaadi_loop"], ideas["order_likho"]]
    scores = {i["id"]: [SCORES, [2, 1, 0, 2]] for i in some}
    a, _ = runs.repeat(crowd, some, scores, settings, 40, seed=1)
    b, _ = runs.repeat(crowd, some, scores, settings, 40, seed=1)
    for key in a:
        assert np.array_equal(a[key], b[key]), key
    assert ((a["unserved_share"] > 0) & (a["unserved_share"] <= 1)).all()
    assert (a["states_passing"] <= 36).all()
    assert (a["buyers_per_install"] < settings["most_who_ever_pay"]["range"][1]).all()


def test_full_supply_leaves_no_state_with_more_demand(crowd, ideas, settings):
    idea = ideas["job_alerts"]
    out, _ = runs.repeat(crowd, [idea], {idea["id"]: [[3, 3, 3, 3]]}, settings, 30, seed=1)
    assert (out["states_passing"] == 0).all()
    out, _ = runs.repeat(crowd, [idea], {idea["id"]: [[0, 0, 0, 0]]}, settings, 30, seed=1)
    assert (out["states_passing"] == 36).all()


def test_swings_find_the_guess_that_matters():
    rng = np.random.default_rng(0)
    decides, noise = rng.uniform(1, 10, size=(2, 1500))
    out = {"earned_per_100": decides[:, None]}
    table = runs.swings(out, pd.DataFrame({"x: decides": decides, "all: noise": noise}), [{"id": "x"}])
    assert table.iloc[0]["guess"] == "decides" and table.iloc[0]["swing"] > 3
    assert table.iloc[1]["swing"] < 1.2


def test_quick_look_at_gate_4_agrees_with_the_full_run(crowd, ideas, settings):
    for name, scores in (("dihaadi_diary", [[0, 1, 1, 2], [0, 0, 0, 2]]), ("order_likho", [[0, 1, 1, 2], [0, 1, 1, 3]])):
        out, _ = runs.repeat(crowd, [ideas[name]], {name: scores}, settings, 600, seed=3)
        full = (out["states_passing"][:, 0] >= 30).mean()
        quick = runs.chance_to_pass(crowd, ideas[name], scores, settings, 30, n_runs=600)
        assert abs(full - quick) < 0.08, name


def test_a_better_notebook_only_makes_it_harder(crowd, ideas, settings):
    chance = [runs.chance_to_pass(crowd, ideas["dihaadi_diary"], [[0, 1, 1, 2]], settings, 30, 200, offline=share)
              for share in (0.1, 0.3, 0.45, 0.6)]
    assert chance == sorted(chance, reverse=True)
    assert chance[0] == 1 and chance[-1] == 0


def test_a_fixed_notebook_share_gives_the_same_answer_in_the_full_run(crowd, ideas, settings):
    name, scores = "dihaadi_diary", [[0, 1, 1, 2], [0, 0, 0, 2]]
    for share in (0.2, 0.42, 0.64):
        out, _ = runs.repeat(crowd, [ideas[name]], {name: scores}, settings, 300, seed=3, offline={name: share})
        full = (out["states_passing"][:, 0] >= 30).mean()
        quick = runs.chance_to_pass(crowd, ideas[name], scores, settings, 30, 300, offline=share)
        assert abs(full - quick) < 0.12, share


def test_one_point_can_tip_an_answer_only_when_it_is_close(crowd, ideas, settings):
    close = runs.what_tips_it(crowd, ideas["dihaadi_diary"], [[0, 1, 1, 2], [0, 0, 0, 2]], settings, 30, True, 300)
    assert [(t["option"], t["step"]) for t in close] == [("offline", 1)]
    assert close[0]["passes_in_if_both"] < 0.2 < close[0]["passes_in"] <= 0.55
    clear = runs.what_tips_it(crowd, ideas["job_alerts"], [[1, 2, 3, 1]] * 2, settings, 30, False, 300)
    assert clear == []


def test_a_score_that_cannot_go_lower_is_not_counted(crowd, ideas, settings):
    nothing = runs.what_tips_it(crowd, ideas["dihaadi_diary"], [[0, 0, 0, 0]] * 2, settings, 30, False, 50)
    assert nothing == []


def test_saving_only_money_counts_as_useful_but_fun_does_not(crowd, ideas, settings):
    money_only = {**ideas["dihaadi_diary"], "id": "money_only", "hours_saved": [0, 0]}
    some = [money_only, ideas["shaadi_loop"], ideas["english_coach"]]
    out, _ = runs.repeat(crowd, some, {i["id"]: [SCORES] for i in some}, settings, 20, seed=1)
    assert run.judge(some, out, settings)["useful"].tolist() == [True, False, True]


# --- The files ---------------------------------------------------------------------------------

def test_every_idea_has_ads_evidence_and_two_scorers(ideas):
    ads = data.load_json("ads.json")["ads"]
    evidence = pd.read_csv(data.DATA / "supply_evidence.csv")
    scores = pd.read_csv(data.DATA / "supply_scores.csv")
    assert set(ads) == set(ideas) == set(evidence["concept"]) == set(scores["concept"])
    assert scores[market.OPTIONS].isin([0, 1, 2, 3]).all().all()
    assert (scores.groupby("concept")["scorer"].nunique() == 2).all()
    for messages in ads.values():
        assert {m["angle"] for m in messages} == {"time", "money", "ease"}
        assert all(re.search("[\u0900-\u097F]", m["hi"]) for m in messages)


def test_ads_make_no_false_promises():
    banned = ["guarantee", "100%", "official app", "government app", "free money", "sure shot", "गारंटी"]
    for messages in data.load_json("ads.json")["ads"].values():
        for m in messages:
            assert not [b for b in banned if b in (m["en"] + m["hi"]).lower()]


def test_low_guess_is_never_above_high_guess(ideas, settings):
    pairs = [i[k] for i in ideas.values() for k in ("need_share", "uses_per_year", "hours_saved", "rupees_per_use")]
    pairs += [v["range"] for v in settings.values() if isinstance(v, dict) and "range" in v]
    assert all(low <= high for low, high in pairs)
