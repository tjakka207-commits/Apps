"""Tests the paid app ideas. Added on 30 December 2026, after the main test. Nothing in the main test changes.

    python -m india_sandbox.paid

It does three things:

1. Counts the rivals in data/paid_rivals.csv and gives points, as PAID_RULE.md says.
2. Puts each idea, at a real price, in front of the same made-up people as the main test.
3. Works out what a new app could earn, from the real downloads of the apps that came out in the last two years.

An idea that fails one of the seven tests is out, however many points it has.
Writes output/paid.csv. Takes about fifteen seconds.
"""
import numpy as np
import pandas as pd

from . import data, market, population, run, runs

PEOPLE, RUNS, SEED = 1_000_000, 1200, 2026  # the same as the main run
GOAL = 25_000  # rupees a month


def load():
    """The ideas, and the rivals that do the same job."""
    info = data.load_json("paid_ideas.json")
    rivals = pd.read_csv(data.DATA / "paid_rivals.csv")
    rivals["age_days"] = (pd.Timestamp(info["read_on"]) - pd.to_datetime(rivals["first_release"])).dt.days
    return info, rivals[rivals["counted"] == "yes"]


def points(apps, payment):
    """The four kinds of points in PAID_RULE.md, and the counts behind them."""
    month = apps["downloads_a_month"].sum()
    good = apps[(apps["rating"] >= 4.2) & (apps["ratings"] >= 500) & (apps["days_since_update"] <= 274)]
    biggest = apps.loc[apps["downloads"].idxmax()]
    rating = biggest["rating"]
    p = {"demand": 0 if month < 5_000 else 1 if month < 20_000 else 2 if month <= 100_000 else 3,
         "supply": {0: 3, 1: 2, 2: 2, 3: 1}.get(len(good), 0),
         "payment": payment,
         "unhappy": 0 if rating >= 4.5 else 1 if rating >= 4.2 else 2 if rating >= 3.8 else 3}
    return {**p, "points": sum(p.values()), "apps": len(apps), "downloads_a_month": round(month),
            "good_apps": len(good), "biggest_app": biggest["app"], "biggest_rating": rating,
            "new_in_180_days": int((apps["age_days"] <= 180).sum()),
            "new_in_90_days": int((apps["age_days"] <= 90).sum()),
            "apps_that_charge": int(apps["price_inside_app"].notna().sum()),
            "middle_top_price": top_prices(apps).median()}


def failed(idea, good_apps):
    """Which of the seven tests in PAID_RULE.md this idea fails. Six are answered by hand, one is counted."""
    by_hand = [test for test, (answer, _) in idea["tests"].items() if answer.startswith("fail")]
    return by_hand + (["few_good_apps"] if good_apps > 3 else [])


def top_prices(apps):
    """The highest price each rival asks inside the app, in rupees."""
    return (apps["price_inside_app"].dropna().str.replace(",", "").str.findall(r"₹([\d.]+)").str[-1].astype(float))


def earnings(apps, price, paying_share, settings, n=20_000, seed=SEED):
    """Rupees a month from new buyers, if your app is like one of the apps that came out in the last two years.
    People who renew after a year are not counted. Apps that were taken down are not in the list either."""
    rng = np.random.default_rng(seed)
    new = apps.loc[apps["age_days"] <= 730, "downloads_a_month"].to_numpy(float)
    a_download_brings = rng.uniform(*paying_share, n) * market.keep_from(price, settings)
    money = rng.choice(new, n) * a_download_brings
    needed = GOAL / (np.mean(paying_share) * market.keep_from(price, settings))
    low, mid, high = np.quantile(money, [0.1, 0.5, 0.9])
    return {"newcomers": len(new), "newcomer_downloads_middle": float(np.median(new)),
            "newcomer_downloads_best": float(new.max()), "earns_low": low, "earns_middle": mid, "earns_high": high,
            "earns_best_newcomer": new.max() * np.mean(paying_share) * market.keep_from(price, settings),
            "downloads_needed": needed, "newcomers_with_enough": int((new >= needed).sum())}


def apps_one_better(scores):
    """The supply scores, with apps serving people one step better. They were given before the last rivals were found."""
    k = market.OPTIONS.index("apps")
    return [[min(3, s + (i == k)) for i, s in enumerate(row)] for row in scores]


def in_the_sandbox(crowd, idea, scores, settings, n_runs=RUNS):
    """Shows the idea to the made-up people at its own price."""
    me = {**idea["sandbox"], "id": idea["id"], "name": idea["name"], "needs_partner": ""}
    at_price = {**settings, "prices": [idea["price_year"]]}
    out, _ = runs.repeat(crowd, [me], scores, at_price, n_runs, seed=SEED + 1)
    # The ad results of a single idea mean nothing: a click is priced against the average idea.
    out["earned_per_100"] = out["cost_per_install"] = np.ones((n_runs, 1))
    verdict = run.judge([me], out, at_price).iloc[0]
    cover = market.middle_cover(crowd, me, scores[idea["id"]], at_price)
    outcome, _ = market.decide(crowd, me, cover, at_price, np.random.default_rng(SEED + 2), idea["price_year"])
    low, mid, high = np.quantile(out["unserved_people"][:, 0], [0.1, 0.5, 0.9])
    # Would the answer survive if a score were one point different?
    tips = runs.what_tips_it(crowd, me, scores[idea["id"]], at_price, run.STATES_NEEDED,
                             bool(verdict["more_demand_than_supply"]), 4 * n_runs)
    better, _ = runs.repeat(crowd, [me], {idea["id"]: apps_one_better(scores[idea["id"]])}, at_price, n_runs, seed=SEED + 1)
    return {"allowed": bool(verdict["legal"]), "must_do": " ".join(verdict["must_do"]),
            "runs_with_more_demand": verdict["runs_with_more_demand"],
            "one_point_that_tips_it": " ".join(x["option"] for x in tips),
            "runs_if_apps_are_better": float((better["states_passing"][:, 0] >= run.STATES_NEEDED).mean()),
            "left_out_share": float(np.median(out["unserved_share"])),
            "left_out_low": low, "left_out_people": mid, "left_out_high": high,
            "would_pay_if_all_heard": float(crowd.w[outcome == 5].sum()),
            "buyers_per_100_downloads": 100 * float(np.median(out["buyers_per_install"]))}


def main():
    info, rivals = load()
    settings = data.load_json("assumptions.json")
    table = pd.read_csv(data.DATA / "paid_supply_scores.csv")
    scores = {k: g[market.OPTIONS].to_numpy().tolist() for k, g in table.groupby("concept")}
    crowd = market.Crowd(population.build_people(PEOPLE, SEED), data.states())
    rows = []
    for idea in info["ideas"]:
        apps = rivals[rivals["need"] == idea["id"]]
        score = points(apps, idea["payment_points"])
        rows.append({"idea": idea["id"], "name": idea["name"], "price_year": idea["price_year"],
                     "fails": " ".join(failed(idea, score["good_apps"])), **score,
                     **earnings(apps, idea["price_year"], info["paying_share"]["range"], settings),
                     **in_the_sandbox(crowd, idea, scores, settings)})
    out = pd.DataFrame(rows)
    out = (out.assign(passes=out["fails"] == "")
           .sort_values(["passes", "points", "middle_top_price"], ascending=False).drop(columns="passes"))
    out.round(4).to_csv(data.OUTPUT / "paid.csv", index=False)
    for _, r in out.iterrows():
        print(f"""
{r['name']}: {'OUT, fails ' + r['fails'] + '. ' if r['fails'] else ''}{r['points']} points (demand {r['demand']}, supply {r['supply']}, payment {r['payment']}, unhappy {r['unhappy']})
  {r['apps']} apps ({r['apps_that_charge']} charge), {r['downloads_a_month']:,} new downloads a month, {r['good_apps']} good, {r['new_in_180_days']} new in 180 days ({r['new_in_90_days']} in 90)
  sandbox at Rs {r['price_year']} a year: {r['left_out_people'] / 1e5:.0f} lakh people not served ({r['left_out_low'] / 1e5:.0f} to {r['left_out_high'] / 1e5:.0f}), more demand in {r['runs_with_more_demand']:.0%} of runs (one point on {r['one_point_that_tips_it'] or 'nothing'} changes that; {r['runs_if_apps_are_better']:.0%} if apps serve people one step better), {r['would_pay_if_all_heard'] / 1e5:.1f} lakh would pay if everyone heard of it
  a new app like the last {r['newcomers']}: middle Rs {r['earns_middle']:,.0f} a month, 1 in 10 above Rs {r['earns_high']:,.0f}, the best about Rs {r['earns_best_newcomer']:,.0f}
  Rs {GOAL:,} a month needs {r['downloads_needed']:,.0f} downloads a month: {r['newcomers_with_enough']} of {r['newcomers']} got that""")


if __name__ == "__main__":
    main()
