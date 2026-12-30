"""Repeats the whole test many times with different guesses, to see which results hold up."""
import numpy as np
import pandas as pd

from .market import OPTIONS, best_price, draw, keep_from, left_out, match, middle_cover, pay_chance

SAMPLE = 4000  # people per idea used to work out how many pay; sums over everyone are exact


def people_in_need(crowd, idea):
    """The smartphone owners an idea is for, as groups: the state, size and access of each group.
    People only differ in "left out" by state and by how well they can use each option, so counting
    them in groups is exact and fast."""
    has_need = np.flatnonzero(match(crowd.people, idea["who"]) & crowd.phone)
    key = np.round(crowd.access[:3, has_need] * 10).astype(int)
    code = crowd.state[has_need] * 1331 + key[0] * 121 + key[1] * 11 + key[2]
    groups, where = np.unique(code, return_inverse=True)
    first = np.zeros(len(groups), int)
    first[where] = np.arange(len(where))
    first = has_need[first]
    return crowd.state[first], np.bincount(where, crowd.w[has_need]), crowd.access[:, first]


def prepare(crowd, idea, scores, settings):
    """Everything about one idea that does not change from run to run."""
    who = match(crowd.people, idea["who"])
    price = best_price(crowd, idea, middle_cover(crowd, idea, scores, settings), settings)
    group_state, group_weight, group_access = people_in_need(crowd, idea)

    audience = match(crowd.people, idea["audience"]) & crowd.phone
    f = 3  # short spoken video in the state's language: see try_ads for the other formats
    react = crowd.w * crowd.watches_video * crowd.understands[f] * crowd.open * audience
    shown = crowd.w * crowd.watches_video * audience
    target = np.flatnonzero(react * who > 0)
    rng = np.random.default_rng(7)
    weight = react[target]
    sample = target[rng.choice(len(target), SAMPLE, p=weight / weight.sum())]
    return {"idea": idea, "scores": scores, "price": price,
            "group_weight": group_weight, "group_state": group_state, "group_access": group_access,
            "react_all": react[~who].sum(), "react_fit": react[who].sum(),
            "shown_all": shown[~who].sum(), "shown_fit": shown[who].sum(), "sample": sample}


def repeat(crowd, ideas, scores, settings, n_runs=1200, seed=11, offline=None):
    """scores[idea id] = list of score lists, one per scorer. Returns a dict of n_runs x ideas arrays,
    and the table of guesses used in each run.
    offline[idea id] = pretend a notebook or a helper serves exactly this share, whatever the scores say."""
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
            if offline and idea["id"] in offline:
                cover[OPTIONS.index("offline")] = offline[idea["id"]]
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


def chance_to_pass(crowd, idea, scores, settings, states_needed, n_runs=1200, seed=21, offline=None,
                   groups=None):
    """Gate 4 on its own, which is quick: the share of runs with more demand than supply.
    offline = pretend a notebook or a helper serves exactly this share, whatever the scores say.
    groups = the result of people_in_need, if you already have it."""
    rng = np.random.default_rng(seed)
    table = np.stack([draw(rng, settings["score_means"][str(s)], n_runs) for s in range(4)], 1)
    scorer = rng.integers(0, len(scores), (n_runs, len(OPTIONS)))
    state, weight, access = groups or people_in_need(crowd, idea)
    people_by_state = np.zeros((len(crowd.state_names), len(state)))  # how many of each group live where
    people_by_state[state, np.arange(len(state))] = weight
    half = people_by_state.sum(axis=1, keepdims=True) / 2
    picked = np.array(scores)[scorer, np.arange(len(OPTIONS))]
    passed = 0
    for mix in np.unique(picked, axis=0):  # runs that use the same four scores are done together
        cover = crowd.cover_by_state(idea["id"], mix, table[(picked == mix).all(axis=1)].T)
        if offline is not None:
            cover[OPTIONS.index("offline")] = offline
        open_need = people_by_state @ left_out(cover[:, state], access[:, :, None])
        passed += ((open_need > half).sum(axis=0) >= states_needed).sum()
    return float(passed / n_runs)


COIN_TOSS = (0.45, 0.55)  # too close to call: another random seed can land on the other side


def what_tips_it(crowd, idea, scores, settings, states_needed, passes_now, n_runs=4800):
    """Does the answer on gate 4 survive if one score were a single point different?
    Returns the changes it does not survive: the answer flips, or becomes a coin toss.
    "scorers" is 1 if moving one scorer is enough. "passes_in" is the share of runs that pass after
    that change, and "passes_in_if_both" the share if both scorers move."""
    groups = people_in_need(crowd, idea)
    # Better options today make it harder to pass, so only one direction can change the answer.
    step, worst = (1, min) if passes_now else (-1, max)

    def after(option, who):
        moved = [[min(3, max(0, v + step)) if (k == option and s in who) else v for k, v in enumerate(one)]
                 for s, one in enumerate(scores)]
        if moved == scores:  # already at 0 or 3
            return None
        return chance_to_pass(crowd, idea, moved, settings, states_needed, n_runs, groups=groups)

    def tips(chance):
        return chance is not None and (chance <= COIN_TOSS[1] if passes_now else chance >= COIN_TOSS[0])

    everyone = range(len(scores))
    found = []
    for k, option in enumerate(OPTIONS):
        both = after(k, everyone)
        if tips(both):
            one = worst((c for c in (after(k, [s]) for s in everyone) if c is not None), default=None)
            found.append({"option": option, "step": step, "scorers": 1 if tips(one) else len(scores),
                          "passes_in": round(one if tips(one) else both, 4), "passes_in_if_both": round(both, 4)})
    return found
