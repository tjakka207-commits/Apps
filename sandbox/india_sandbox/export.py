"""Writes explorer/data.js, the data behind the map page (explorer/index.html)."""
import json

import numpy as np

from . import data, market
from .population import SCHOOLING_NAMES

EXPLORER = data.DATA.parent / "explorer"


def pick_people(people, state_codes, n_states, rng):
    """Twelve people per state: one for each kind of work, plus one more daily-wage worker."""
    work = people["work"].cat.codes.to_numpy()
    kinds = list(people["work"].cat.categories)
    wanted = list(range(len(kinds))) + [kinds.index("daily-wage worker")]
    chosen = []
    for s in range(n_states):
        here = np.flatnonzero(state_codes == s)
        used = []
        for kind in wanted:
            options = np.setdiff1d(here[work[here] == kind], used)
            used.append(rng.choice(options if len(options) else np.setdiff1d(here, used)))
        chosen += used
    return np.array(chosen)


def measures(people, w, group, n):
    """Shares (%) and average spending for each of n groups of people."""
    age = people["age"].to_numpy()
    everyone, adults = np.ones(len(w), bool), age >= 15

    def share(what, among):
        return np.round(100 * np.bincount(group, w * (people[what].to_numpy() & among), n)
                        / np.bincount(group, w * among, n), 1)

    spend = np.bincount(group, w * people["monthly_spend"].to_numpy(), n) / np.bincount(group, w, n)
    return {"online": share("internet", everyone), "phone": share("own_smartphone", adults),
            "upi": share("upi", adults), "read": share("literate", age >= 7),
            "hindi": share("speaks_hindi", everyone), "urban": share("urban", everyone),
            "spend": np.round(spend, -1)}


def state_facts(people, crowd):
    """What each state looks like, worked out from its people."""
    w, s = crowd.w, crowd.state
    table = measures(people, w, s, len(crowd.state_names))
    adults = people["age"].to_numpy() >= 15
    facts = []
    raw = data.states().set_index("state")
    for i, name in enumerate(crowd.state_names):
        here = s == i
        languages = people.loc[here].groupby("main_language", observed=True)["stands_for"].sum()
        languages = (100 * languages / languages.sum()).sort_values(ascending=False)
        jobs = people.loc[here & adults].groupby("work", observed=True)["stands_for"].sum()
        jobs = (100 * jobs / jobs.sum()).sort_values(ascending=False)
        r = raw.loc[name]
        facts.append({
            "name": name, "code": r["code"], "kind": "State" if r["kind"] == "State" else "Union territory",
            "capital": r["capital"], "government": r["government"], "second_house": r["legislative_council"] == "yes",
            "official": r["official_languages"], "portal": r["service_portal"], "people": int(r["pop_2026"]),
            "languages": [[k, round(v)] for k, v in languages.drop("other", errors="ignore").head(3).items()],
            "work": [[k, round(v)] for k, v in jobs.head(4).items()],
            **{k: float(v[i]) for k, v in table.items()}})
    return facts


def write(people, crowd, ideas, verdict, by_state, ads, decisions, pick, check_table, languages, summary, settings):
    texts = data.load_json("ads.json")["ads"]
    scores = data.pd.read_csv(data.DATA / "supply_scores.csv")
    evidence = data.pd.read_csv(data.DATA / "supply_evidence.csv")
    later = data.load_json("later_research.json")["ideas"]
    left_count = by_state.pivot(index="idea", columns="state", values="not_served")[crowd.state_names]
    rows = verdict.set_index("idea")
    out_ideas = []
    for idea in ideas:
        r = rows.loc[idea["id"]]
        two = scores[scores["concept"] == idea["id"]].set_index("scorer")
        tests = ads[ads["idea"] == idea["id"]]
        out_ideas.append({
            "id": idea["id"], "name": idea["name"], "pitch": idea["pitch"], "need": idea["need"],
            "partner": idea["needs_partner"], "note": idea.get("note", ""), "basis": idea["basis"],
            "later": later.get(idea["id"]),  # what was found after the results, if anything
            "gates": [bool(r["legal"]), bool(r["useful"]), bool(r["build_alone"]), bool(r["more_demand_than_supply"])],
            "passes": bool(r["passes_all"]), "gate_runs": round(100 * r["runs_with_more_demand"]),
            "left": [round(100 * r[k], 3) for k in ("unserved_share_low", "unserved_share", "unserved_share_high")],
            "earned": [round(r[k], 4) for k in ("earned_per_100_low", "earned_per_100", "earned_per_100_high")],
            "price": int(r["price"]), "buyers": round(100 * r["buyers_per_install"], 2),
            "people": {k: int(r[k]) for k in ("need_it", "served_with_phone", "not_served", "would_pay")},
            "tips": [[market.OPTIONS.index(t["option"]), t["step"], t["scorers"], round(100 * t["passes_in"])]
                     for t in summary["one_point_that_tips_it"][idea["id"]]],
            "served_by": [int(r[f"served_by_{o}"]) for o in market.OPTIONS],
            "scores": {"builder": two.loc["builder", market.OPTIONS].astype(int).tolist(),
                       "reviewer": two.loc["independent reviewer", market.OPTIONS].astype(int).tolist(),
                       "why": two.loc["independent reviewer", "why"]},
            "evidence": evidence.loc[evidence["concept"] == idea["id"],
                                     ["option_type", "option", "what_was_found", "source"]].values.tolist(),
            "must_do": r["must_do"],
            "left_count_by_state": left_count.loc[idea["id"]].astype(int).tolist(),
            "messages": [[m["angle"], m["en"], m["hi"]] for m in texts[idea["id"]]],
            "ads": [[market.FORMATS.index(f), a, round(e, 4)] for f, a, e in
                    tests[["format", "message", "earned_per_100"]].values]})

    sample = people.iloc[pick]
    out_people = []
    for k, (row, p) in enumerate(zip(pick, sample.to_dict("records"))):
        out_people.append({
            "id": p["person"], "state": int(crowd.state[row]), "stands_for": round(p["stands_for"]),
            "woman": p["female"], "age": p["age"], "town": p["urban"], "district": p["district"].split(", ")[0],
            "work": p["work"], "school": SCHOOLING_NAMES[p["schooling"]], "language": p["main_language"],
            "reads": [x for x, yes in (("Hindi", p["reads_hindi"]), ("English", p["reads_english"]),
                                       ("the state's language", p["reads_state_language"])) if yes],
            "income": p["monthly_income"], "spend": p["monthly_spend"], "online": p["internet"],
            "phone": p["own_smartphone"], "upi": p["upi"],
            "choice": [int(decisions[i["id"]][0][row]) for i in ideas],
            "served_by": [int(decisions[i["id"]][1][row]) for i in ideas]})

    india = measures(people, crowd.w, np.zeros(len(people), int), 1)
    content = {
        "summary": {k: v for k, v in summary.items() if k != "one_point_that_tips_it"},
        "india": {k: float(v[0]) for k, v in india.items()}, "outcomes": market.OUTCOMES,
        "options": ["Government", "Google, WhatsApp, AI", "Small apps", "Offline help or habit"],
        "formats": market.FORMATS, "map": data.load_json("map.json"), "states": state_facts(people, crowd),
        "ideas": out_ideas, "people": out_people, "rules": data.load_json("policies.json")["rules"],
        "government": data.load_json("government.json"),
        "checks": check_table[["measure", "sandbox", "published", "kind", "source"]].round(1).values.tolist(),
        "languages": languages.values.tolist()}
    EXPLORER.mkdir(exist_ok=True)
    with open(EXPLORER / "data.js", "w", encoding="utf-8") as f:
        f.write("// Written by india_sandbox/export.py. Do not edit by hand.\nwindow.SANDBOX = ")
        json.dump(content, f, ensure_ascii=False, separators=(",", ":"), default=lambda v: v.item())
        f.write(";\n")
    return EXPLORER / "data.js"
