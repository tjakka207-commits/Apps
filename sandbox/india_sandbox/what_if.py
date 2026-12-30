"""Extra checks, added after the first results and an outside review.

Each one changes a single thing, repeats the test and shows whether the answer changes.

    python -m india_sandbox.what_if

Takes about a minute and writes output/what_if.csv. Compare it with output/ideas.csv.

The last three were added on 30 December 2026, after a second round of research on Dihaadi Diary
(docs/step1-dihaadi-diary-research.md). They try out what that research found. The scores and guesses
of the main test were not changed. The second of the three counts everyone who writes their days down as
well served. That is generous to the notebook.
"""
import numpy as np
import pandas as pd

from . import data, market, population, run, runs

PEOPLE, RUNS, SEED = 1_000_000, 1200, 2026  # the same as the main run
ONLINE_IN_SURVEY = 732e6  # internet users if as many people were online as NFHS-6 (2023-24) found


def main():
    ideas = data.load_json("concepts.json")["ideas"]
    settings = data.load_json("assumptions.json")
    scores = run.load_scores()
    states = data.states()
    tables = []

    def test(name, crowd, settings=settings, scores=scores, ideas=ideas, offline=None, only=None):
        out, _ = runs.repeat(crowd, ideas, scores, settings, RUNS, seed=SEED + 1, offline=offline)
        table = run.judge(ideas, out, settings)
        table.insert(0, "what_if", name)
        table["runs_where_any_idea_earns_back_its_ads"] = (out["earned_per_100"] >= 100).any(axis=1).mean()
        tables.append(table if only is None else table[table["idea"] == only])

    people = population.build_people(PEOPLE, SEED)
    crowd = market.Crowd(people, states)
    test("an install costs only 3 to 15 rupees", crowd,
         settings={**settings, "cost_per_install": {"range": [3, 15]}})
    # Trial scores from the outside reviewer. Nobody counted how many such games there are.
    test("Shaadi Loop only competes with playable Hindi story games", crowd,
         scores={**scores, "shaadi_loop": [[0, 1, 1, 1]] * 2})

    usual = crowd.access  # how well people can use each kind of option, from 0 to 1
    partly = (usual > 0) & (usual < 1)
    crowd.access = np.where(partly, usual / 2, usual)
    test("people who read little can use today's options half as well", crowd)
    crowd.access = np.where(partly, (1 + usual) / 2, usual)
    test("people who read little can use today's options much better", crowd)

    population.TARGETS["internet_users"] = ONLINE_IN_SURVEY
    test("fewer people are online, as in the 2023-24 survey",
         market.Crowd(population.build_people(PEOPLE, SEED), states))

    # What the second round of research found about one idea. These use the usual crowd again.
    crowd.access = usual
    diary = "dihaadi_diary"
    test("free apps where workers keep their own record count one point more", crowd, only=diary,
         scores={**scores, diary: [[a + (o == "apps") for a, o in zip(s, market.OPTIONS)] for s in scores[diary]]})
    test("64 of 100 day workers already write their days down, as in Colorado", crowd, only=diary,
         offline={diary: 0.64})
    test("only 10 to 20 of 100 day workers have pay trouble, as in the city studies", crowd, only=diary,
         ideas=[{**i, "need_share": [0.1, 0.2]} if i["id"] == diary else i for i in ideas])

    table = pd.concat(tables)[["what_if", "idea", "passes_all", "runs_with_more_demand", "unserved_share",
                               "unserved_people", "earned_per_100", "runs_where_any_idea_earns_back_its_ads"]]
    table.round(4).to_csv(data.OUTPUT / "what_if.csv", index=False)
    for name, t in table.groupby("what_if", sort=False):
        print(f"\nWhat if {name}?\n  passes all four tests: {', '.join(t.loc[t['passes_all'], 'idea']) or 'none'}")
        for idea, r in t[t["idea"].isin(["dihaadi_diary", "shaadi_loop"])].set_index("idea").iterrows():
            print(f"  {idea}: more demand in {r['runs_with_more_demand']:.0%} of runs, {r['unserved_share']:.0%} "
                  f"left out ({r['unserved_people'] / 1e7:.2f} crore), Rs {r['earned_per_100']:.2f} per Rs 100 of ads")
        print(f"  some idea earns back its ads in {r['runs_where_any_idea_earns_back_its_ads']:.1%} of runs")


if __name__ == "__main__":
    main()
