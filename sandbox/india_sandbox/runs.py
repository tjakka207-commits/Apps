"""Repeats the whole test many times with different guesses, to see which results hold up."""
import numpy as np
import pandas as pd

from .market import OPTIONS, best_price, draw, keep_from, left_out, match, middle_cover, pay_chance

SAMPLE = 4000  # people per idea used to work out how many pay; sums over everyone are exact


def prepare(crowd, idea, scores, settings):
    """Everything about one idea that does not change from run to run."""
    who = match(crowd.people, idea["who"])
    has_need = np.flatnonzero(who & crowd.phone)
    price = best_price(crowd, idea, middle_cover(crowd, idea, scores, settings), settings)

    # People only differ in "left out" by state and by how well they can use each option,
    # so group them. This makes the state-by-state result exact and fast.
    key = np.round(crowd.access[:3, has_need] * 10).astype(int)
    code = crowd.state[has_need] * 1331 + key[0] * 121 + key[1] * 11 + key[2]
    groups, where = np.unique(code, return_inverse=True)
    first = np.zeros(len(groups), int)
    first[where] = np.arange(len(where))
    first = has_need[first]

    audience = match(crowd.people, idea["audience"]) & crowd.phone
    f = 3  # short spoken video in the state's language: see try_ads for the other formats
    react = crowd.w * crowd.watches_video * crowd.understands[f] * crowd.open * audience
    shown = crowd.w * crowd.watches_video * audience
    target = np.flatnonzero(react * who > 0)
    rng = np.random.default_rng(7)
    weight = react[target]
    sample = target[rng.choice(len(target), SAMPLE, p=weight / weight.sum())]
    return {"idea": idea, "scores": scores, "price": price,
            "group_weight": np.bincount(where, crowd.w[has_need]), "group_state": crowd.state[first],
            "group_access": crowd.access[:, first],
            "react_all": react[~who].sum(), "react_fit": react[who].sum(),
            "shown_all": shown[~who].sum(), "shown_fit": shown[who].sum(), "sample": sample}


def repeat(crowd, ideas, scores, settings, n_runs=1200, seed=11):
    """scores[idea id] = list of score lists, one per scorer. Returns a dict of n_runs x ideas arrays,
    and the table of guesses used in each run."""
    rng = np.random.default_rng(seed)
    shared = {k: draw(rng, v["range"], n_runs) for k, v in settings.items()
              if isinstance(v, dict) and "range" in v}
    cover_table = np.stack([draw(rng, settings["score_means"][str(s)], n_runs) for s in range(4)], 1)
    guesses = {f"all: {k}": v for k, v in shared.items()}
    guesses.update({f"all: share served at score {s}": cover_table[:, s] for s in range(4)})
    names = ["unserved_share", "states_passing", "unserved_people", "reaction", "earned_per_install",
             "buyers_per_install"]
    out = {k: np.zeros((n_runs, len(ideas))) for k in names}
    n_states = len(crowd.state_names)

    for j, idea in enumerate(ideas):
        p = prepare(crowd, idea, scores[idea["id"]], settings)
        own = {k: draw(rng, idea[k], n_runs) for k in
               ("need_share", "uses_per_year", "hours_saved", "rupees_per_use")}
        scorer = rng.integers(0, len(p["scores"]), (n_runs, 4))
        for k, v in own.items():
            guesses[f"{idea['id']}: {k}"] = v
        s = p["sample"]
        people = (crowd.hour_value[s], crowd.price_feel[s], crowd.upi[s], crowd.state[s], crowd.access[:, s])
        out.setdefault("price", np.zeros(len(ideas)))[j] = p["price"]
        for r in range(n_runs):
            picked = [p["scores"][scorer[r, o]][o] for o in range(4)]
            cover = crowd.cover_by_state(idea["id"], picked, cover_table[r])
            left = left_out(cover[:, p["group_state"]], p["group_access"])
            need = own["need_share"][r]
            open_need = np.bincount(p["group_state"], p["group_weight"] * left, n_states)
            total = np.bincount(p["group_state"], p["group_weight"], n_states)
            out["unserved_share"][r, j] = open_need.sum() / total.sum()
            out["states_passing"][r, j] = (open_need > total / 2).sum()
            out["unserved_people"][r, j] = need * open_need.sum()

            hour_value, feel, upi, state, access = people
            left_s = left_out(cover[:, state], access)
            value = own["uses_per_year"][r] * (
                own["hours_saved"][r] * hour_value * shared["time_people_pay_for"][r] + own["rupees_per_use"][r])
            pays = pay_chance(value, p["price"], feel, upi, shared["most_who_ever_pay"][r],
                              shared["price_pickiness"][r])
            aim, curious = shared["ad_aim"][r], shared["curious_clicks"][r]
            fit = aim * p["react_fit"]
            wants = need * left_s.mean()
            installs = curious * p["react_all"] + fit * (wants + curious * (1 - wants))
            buyers = fit * need * (left_s * pays).mean()
            out["reaction"][r, j] = installs / (p["shown_all"] + aim * p["shown_fit"])
            out["buyers_per_install"][r, j] = buyers / installs
            out["earned_per_install"][r, j] = keep_from(p["price"], settings) * buyers / installs

    market = shared["cost_per_install"][:, None]
    out["cost_per_install"] = market * out["reaction"].mean(axis=1, keepdims=True) / out["reaction"]
    out["earned_per_100"] = 100 * out["earned_per_install"] / out["cost_per_install"]
    return out, pd.DataFrame(guesses)


def swings(out, guesses, ideas):
    """How far each idea's earnings move between the lowest and the highest third of each guess.
    The guess with the biggest swing is the one worth checking in real life first."""
    rows = []
    for j, idea in enumerate(ideas):
        earned = out["earned_per_100"][:, j]
        for name in guesses.columns:
            owner, guess = name.split(": ")
            if owner in ("all", idea["id"]):
                x = guesses[name].to_numpy()
                low, high = np.quantile(x, [1 / 3, 2 / 3])
                rows.append((idea["id"], guess, np.median(earned[x <= low]), np.median(earned[x >= high])))
    table = pd.DataFrame(rows, columns=["idea", "guess", "earned_if_low", "earned_if_high"])
    ends = table[["earned_if_low", "earned_if_high"]]
    table["swing"] = ends.max(axis=1) / ends.min(axis=1).clip(lower=1e-9)
    return table.sort_values(["idea", "swing"], ascending=[True, False]).reset_index(drop=True)


def stress_test(crowd, idea, scores, settings, states_needed, n_runs=1200, seed=21):
    """Would the idea still have more demand than supply if one kind of existing option were a
    step better than both scorers think? Returns the share of runs that still pass."""
    result = {}
    for o, option in enumerate(OPTIONS):
        harder = [[min(3, v + 1) if k == o else v for k, v in enumerate(one)] for one in scores]
        out, _ = repeat(crowd, [idea], {idea["id"]: harder}, settings, n_runs, seed)
        result[option] = float((out["states_passing"][:, 0] >= states_needed).mean())
    return result
