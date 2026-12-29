"""Runs the whole sandbox and writes the results to sandbox/output/.

    cd sandbox
    python -m india_sandbox.run

Takes under a minute. The same seed always gives the same result.
"""
import argparse
import json
import time

import numpy as np
import pandas as pd

from . import checks, data, export, market, policy, population, runs

STATES_NEEDED = 30


def load_scores():
    """Supply scores by idea: one list of four numbers per scorer."""
    table = pd.read_csv(data.DATA / "supply_scores.csv")
    return {idea: g[market.OPTIONS].to_numpy().tolist() for idea, g in table.groupby("concept")}


def language_reach(people):
    """How many smartphone owners an app reaches as you add languages, in text and by voice."""
    skills = ["literate", "reads_english", "reads_hindi", "speaks_hindi", "reads_state_language",
              "speaks_state_language"]
    # People with the same languages and reading skills are counted together, which is exact and quick.
    p = people.loc[people["own_smartphone"] & (people["age"] >= 18),
                   ["main_language", "state", *skills, "stands_for"]]
    p = p.groupby(["main_language", "state", *skills], observed=True)["stands_for"].sum().reset_index()
    w = p["stands_for"].to_numpy()
    own = p["main_language"].astype(str).to_numpy()
    state_language = p["state"].astype(str).map(data.states().set_index("state")["main_language"]).to_numpy(str)
    options = sorted((set(own) | set(state_language)) - {"other", "english", "hindi"})

    def reached(language, voice):
        if language == "english":
            return p["reads_english"].to_numpy()
        knows = p["speaks_state_language"] if voice else p["reads_state_language"]
        mine = np.ones(len(p), bool) if voice else p["literate"].to_numpy()
        hit = ((own == language) & mine) | ((state_language == language) & knows.to_numpy())
        if language == "hindi":
            hit |= (p["speaks_hindi"] if voice else p["reads_hindi"]).to_numpy()
        return hit

    rows, chosen = [], []
    text = voice = np.zeros(len(p), bool)
    for step in range(10):
        if step < 2:
            best = ["english", "hindi"][step]
        else:  # then always the language that adds the most people
            best = max((x for x in options if x not in chosen),
                       key=lambda x: w[reached(x, True) & ~voice].sum())
        chosen.append(best)
        text, voice = text | reached(best, False), voice | reached(best, True)
        rows.append({"languages": "English only" if step == 0 else f"+ {best.capitalize()}",
                     "text_reach_percent": round(100 * w[text].sum() / w.sum(), 1),
                     "voice_reach_percent": round(100 * w[voice].sum() / w.sum(), 1)})
    return pd.DataFrame(rows)


def spread(values):
    return [float(x) for x in np.quantile(values, [0.1, 0.5, 0.9])]


def judge(ideas, out, settings):
    """Apply DECISION_RULE.md."""
    rows = []
    for j, idea in enumerate(ideas):
        legal, _, must_do = policy.check(idea)
        saves = idea.get("saves", "time or money")
        useful = saves == "builds a skill" or (
            saves == "time or money" and max(idea["hours_saved"][1], idea["rupees_per_use"][1]) > 0)
        gate4 = float((out["states_passing"][:, j] >= STATES_NEEDED).mean())
        rows.append({"idea": idea["id"], "name": idea["name"], "legal": legal, "useful": bool(useful),
                     "build_alone": idea["needs_partner"] == "", "runs_with_more_demand": round(gate4, 3),
                     "more_demand_than_supply": gate4 > 0.5, "must_do": [r["id"] for r in must_do],
                     "price": int(out["price"][j])})
    table = pd.DataFrame(rows)
    table["passes_all"] = table[["legal", "useful", "build_alone", "more_demand_than_supply"]].all(axis=1)
    table["passes_first_three"] = table[["legal", "useful", "build_alone"]].all(axis=1)
    for name, column in (("passes_all", "first_place_share"), ("passes_first_three", "first_place_share_ignoring_gate4")):
        inside = table[name].to_numpy()
        table[column] = 0.0
        if inside.any():
            earned = np.where(inside, out["earned_per_100"], -1)
            table[column] = np.bincount(earned.argmax(axis=1), minlength=len(ideas)) / len(earned)
    for key in ("unserved_share", "unserved_people", "states_passing", "earned_per_100",
                "buyers_per_install", "cost_per_install"):
        low, mid, high = zip(*(spread(out[key][:, j]) for j in range(len(ideas))))
        table[f"{key}_low"], table[key], table[f"{key}_high"] = low, mid, high
    return table


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--people", type=int, default=1_000_000)
    parser.add_argument("--runs", type=int, default=1200)
    parser.add_argument("--seed", type=int, default=2026)
    args = parser.parse_args()
    start = time.time()
    out_dir = data.OUTPUT
    out_dir.mkdir(exist_ok=True)

    ideas = data.load_json("concepts.json")["ideas"]
    settings = data.load_json("assumptions.json")
    states = data.states()
    scores = load_scores()

    people = population.build_people(args.people, args.seed)
    check_table = checks.compare(people)
    check_table.to_csv(out_dir / "checks.csv", index=False)
    print(f"{len(people):,} people built in {time.time() - start:.0f}s")

    crowd = market.Crowd(people, states)
    out, guesses = runs.repeat(crowd, ideas, scores, settings, args.runs, seed=args.seed + 1)
    verdict = judge(ideas, out, settings)
    print(f"{args.runs:,} repeated runs done at {time.time() - start:.0f}s")

    # The single middle run, in which every person decides for themselves.
    rng = np.random.default_rng(args.seed + 2)
    decisions, by_state, ads = {}, [], []
    for j, idea in enumerate(ideas):
        cover = market.middle_cover(crowd, idea, scores[idea["id"]], settings)
        price = int(out["price"][j])
        outcome, served_by = market.decide(crowd, idea, cover, settings, rng, price)
        decisions[idea["id"]] = (outcome, served_by)
        counts = np.bincount(crowd.state * 6 + outcome, crowd.w, 36 * 6).reshape(36, 6)
        served_by_counts = np.bincount(served_by[outcome == 1], crowd.w[outcome == 1], 4)
        for option, number in zip(market.OPTIONS, served_by_counts):
            verdict.loc[j, f"served_by_{option}"] = round(number)
        # The gate looks at smartphone owners who have the need. Chances are used here, not single
        # yes/no choices, so that small states are not left to luck.
        owners = market.match(people, idea["who"]) & crowd.phone
        alone = market.left_out(cover[:, crowd.state[owners]], crowd.access[:, owners])
        left = np.bincount(crowd.state[owners], crowd.w[owners] * alone, 36)
        phone_served = np.bincount(crowd.state[owners], crowd.w[owners] * (1 - alone), 36)
        both = (outcome == 1) & crowd.phone  # has a good option and owns a smartphone
        served_owners = np.bincount(crowd.state[both], crowd.w[both], 36)
        for s, name in enumerate(crowd.state_names):
            c = counts[s]
            served = phone_served[s]
            by_state.append({"state": name, "idea": idea["id"], "need_it": round(c[1:].sum()),
                             "already_served": round(c[1]), "served_with_phone": round(served_owners[s]),
                             "no_smartphone": round(c[2]),
                             "not_served": round(c[3:].sum()), "would_pay": round(c[5]),
                             "left_out_percent": round(100 * left[s] / max(left[s] + served, 1e-9), 1)})
        ads += market.try_ads(crowd, idea, cover, settings, price)
    by_state = pd.DataFrame(by_state)
    by_state.to_csv(out_dir / "by_state.csv", index=False)

    ads = pd.DataFrame(ads)
    video = ads[(ads["format"] == market.FORMATS[3]) & (ads["message"] == "ease")]
    ads["cost_per_install"] = (market.middle(settings["cost_per_install"]["range"])
                               * video["reaction"].mean() / ads["reaction"])
    ads["earned_per_100"] = 100 * ads["earned_per_install"] / ads["cost_per_install"]
    ads.round(4).to_csv(out_dir / "ads.csv", index=False)

    runs.swings(out, guesses, ideas).round(3).to_csv(out_dir / "what_matters_most.csv", index=False)
    # How solid is each answer? Move every score by one point and see if gate 4 changes its mind.
    tips = {idea["id"]: runs.what_tips_it(crowd, idea, scores[idea["id"]], settings, STATES_NEEDED,
                                          bool(passed), 4 * args.runs)  # more runs, less noise
             for idea, passed in zip(ideas, verdict["more_demand_than_supply"])}
    verdict["scorers_needed_to_tip_it"] = [min((t["scorers"] for t in tips[i]), default=0)
                                           for i in verdict["idea"]]  # 0 = nothing tips it
    notebook = {idea["id"]: {f"{share:.0%}": runs.chance_to_pass(
                    crowd, idea, scores[idea["id"]], settings, STATES_NEEDED, args.runs, offline=share)
                             for share in (.30, .35, .40, .45, .50)}
                for idea, passed in zip(ideas, verdict["passes_all"]) if passed}
    languages = language_reach(people)
    languages.to_csv(out_dir / "languages.csv", index=False)

    national = by_state.groupby("idea")[["need_it", "already_served", "served_with_phone", "no_smartphone",
                                         "not_served", "would_pay"]].sum()
    verdict = verdict.merge(national, left_on="idea", right_index=True)
    verdict.to_csv(out_dir / "ideas.csv", index=False)

    # Twelve people from every state, with what each one decided about every idea.
    pick = export.pick_people(people, crowd.state, len(states), rng)
    sample = people.iloc[pick].copy()
    for idea in ideas:
        outcome, served_by = (x[pick] for x in decisions[idea["id"]])
        sample[f"on_{idea['id']}"] = [
            market.OUTCOMES[o] + (f" ({market.OPTIONS[b].replace('_', ' ')})" if o == 1 else "")
            for o, b in zip(outcome, served_by)]
    sample.round(2).to_csv(out_dir / "sample_people.csv", index=False)

    summary = {"people": args.people, "runs": args.runs, "seed": args.seed,
               "women_online_gap_points": round(checks.women_online_gap(check_table), 1),
               "passed": verdict.loc[verdict["passes_all"], "idea"].tolist(),
               "one_point_that_tips_it": tips,
               "runs_that_pass_if_a_notebook_serves_this_share": notebook,
               "runs_where_any_idea_earns_back_its_ads":
                   round(float((out["earned_per_100"] >= 100).any(axis=1).mean()), 4)}
    with open(out_dir / "summary.json", "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=1)
    export.write(people, crowd, ideas, verdict, by_state, ads, decisions, pick, check_table, languages,
                 summary, settings)

    show = verdict.sort_values("earned_per_100", ascending=False)
    print(f"\nfinished in {time.time() - start:.0f}s\n")
    print(show[["name", "passes_all", "passes_first_three", "runs_with_more_demand", "states_passing",
                "unserved_share", "price", "earned_per_100_low", "earned_per_100", "earned_per_100_high",
                "first_place_share", "first_place_share_ignoring_gate4"]].round(2).to_string(index=False))


if __name__ == "__main__":
    main()
