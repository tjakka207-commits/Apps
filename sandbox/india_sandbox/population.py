"""Builds the people of the sandbox.

Each row is one made-up person. No row is a real person. What is real is the mix: how many
people live in each district, how old they are, whether they can read, what work they do,
whether they use the internet. Those shares come from the census and national surveys, and
TARGETS below lists the published numbers the sandbox is tuned to hit.

Because 142 crore rows would not fit on a computer, each row stands for many real people.
The `stands_for` column says how many. Always multiply by it when you count people.
"""
import numpy as np
import pandas as pd

from . import data

# Published numbers the sandbox is tuned to match. "estimate" marks the ones that are my own
# estimate because I could not find a published figure. Sources: data/SOURCES.md.
TARGETS = {
    "urban_share": 0.358,            # estimate: between 31.1% (2011) and 39% (2036 projection)
    "under_15_share": 0.236,         # estimate: between published 2021 and 2036 projections
    "age_60_plus_share": 0.115,      # halfway between 10.1% (2021) and 13.1% (2031)
    "literate_7_plus": {("urban", "M"): 0.931, ("urban", "F"): 0.848,   # PLFS 2025
                        ("rural", "M"): 0.848, ("rural", "F"): 0.703},
    # estimate: NFHS-5 (2019-21) figures of 41.0% and 50.2%, moved on at the pace since NFHS-4
    "class_10_ages_15_49": {"F": 0.47, "M": 0.54},
    "graduate_15_plus": 0.13,        # estimate
    "working_15_plus": {"M": 0.766, "F": 0.386},  # estimate of the split; total is PLFS 2025
    "farming_share_of_workers": 0.430,   # PLFS 2025
    "farm_labour_share_of_workers": 0.105,  # estimate: about half of all casual work
    "salaried_share_of_workers": 0.236,  # PLFS 2025
    "casual_share_of_workers": 0.202,    # PLFS 2025
    "small_businesses": 79.2e6,      # ASUSE 2025
    "women_ever_internet": 0.643,    # NFHS-6 (2023-24), ages 15-49
    "men_ever_internet": 0.805,      # NFHS-6 (2023-24), ages 15-49
    "internet_users": 958e6,         # IAMAI-Kantar 2025, all ages
    "short_video_users": 588e6,      # IAMAI-Kantar 2025
    "upi_users": 554.9e6,            # Finance Ministry reply to Parliament, June 2026
    "hindi_speakers_share": 0.60,    # estimate: 57.1% in the 2011 census (recalled), and rising
    "english_readers_share": 0.13,   # estimate: census 2011 counted 10.6% who know English
    "people_per_household": 4.3,     # estimate
    "households_with_vehicle": 0.58,  # estimate: about half had a two-wheeler in NFHS-5
    "homes_with_paid_help": 35e6,    # estimate, very uncertain
}

# Share aged 60+ in 2026 where the sources give enough to work it out. Others are estimated
# from the state's share of children (fewer children means more elders).
KNOWN_ELDER_SHARE = {"Kerala": 0.187, "Tamil Nadu": 0.159, "Himachal Pradesh": 0.151,
                     "Andhra Pradesh": 0.144}

# Average monthly pay in rupees (PLFS 2025). Casual pay is the daily rate times 21 days.
MONTHLY_PAY = {("salaried", "M"): 24217, ("salaried", "F"): 18353,
               ("self", "M"): 17914, ("self", "F"): 6374,
               ("casual", "M"): 455 * 21, ("casual", "F"): 315 * 21}
PRICE_RISE_SINCE_2024 = 1.12  # estimate, to bring 2023-24 spending to 2026 rupees

MIN_PEOPLE_PER_STATE = 3000  # so that small places like Lakshadweep still have enough people


def sigmoid(x):
    return 1 / (1 + np.exp(-x))


def logit(p):
    p = np.clip(p, 0.002, 0.998)
    return np.log(p / (1 - p))


def shift_to_match(score, weight, target):
    """Find the one number to add to every score so the weighted average chance = target."""
    low, high = -12.0, 12.0
    for _ in range(40):
        mid = (low + high) / 2
        if np.average(sigmoid(score + mid), weights=weight) < target:
            low = mid
        else:
            high = mid
    return (low + high) / 2


def by_age(age, steps):
    """Look up a value by age. steps = [(age from which it applies, value), ...]."""
    starts = np.array([s for s, _ in steps])
    values = np.array([v for _, v in steps], dtype=float)
    return values[np.searchsorted(starts, age, side="right") - 1]


def split_exactly(expected, total):
    """Share out `total` people in proportion to `expected`, in whole numbers."""
    exact = expected / expected.sum() * total
    whole = np.floor(exact).astype(int)
    left = total - whole.sum()
    whole[np.argsort(-(exact - whole), kind="stable")[:left]] += 1
    return whole


def place_people(n_people):
    """Decide how many sandbox people live in each district, by town/village and sex."""
    d = data.districts()
    s = data.states().set_index("state")
    rural = d["rural_m_people"] + d["rural_f_people"]
    urban = d["urban_m_people"] + d["urban_f_people"]
    pop_2011 = rural + urban
    growth = s["pop_2026"] / pop_2011.groupby(d["state"]).sum()
    pop_2026 = pop_2011 * d["state"].map(growth)

    share = (urban / pop_2011).to_numpy(copy=True)
    mixed = (share > 0) & (share < 1)
    fixed = (pop_2026 * share)[~mixed].sum()
    goal = (TARGETS["urban_share"] * pop_2026.sum() - fixed) / pop_2026[mixed].sum()
    move = shift_to_match(logit(share[mixed]), pop_2026[mixed], goal)
    share[mixed] = sigmoid(logit(share[mixed]) + move)

    cells = []
    for area, area_share in (("rural", 1 - share), ("urban", share)):
        total = d[f"{area}_m_people"] + d[f"{area}_f_people"]
        for sex in ("M", "F"):
            of_sex = (d[f"{area}_{sex.lower()}_people"] / total.where(total > 0)).fillna(0)
            cells.append(pd.DataFrame({"d": d.index, "state": d["state"], "area": area,
                                       "sex": sex, "real_people": pop_2026 * area_share * of_sex}))
    cells = pd.concat(cells, ignore_index=True)

    real = cells.groupby("state")["real_people"].sum()
    extra = split_exactly(real.to_numpy(), n_people - MIN_PEOPLE_PER_STATE * len(real))
    n_state = pd.Series(MIN_PEOPLE_PER_STATE + extra, index=real.index)
    cells["n"] = 0
    for state, g in cells.groupby("state"):
        cells.loc[g.index, "n"] = split_exactly(g["real_people"].to_numpy(), n_state[state])
    cells["stands_for"] = cells["state"].map(real / n_state)
    return d, s, cells


def draw_ages(rng, state, urban, survey, states):
    """Give everyone an age, using each state's share of children and elders."""
    children = {(st, u): survey.loc[st, "under15_urban" if u else "under15_rural"] / 100
                for st in states.index for u in (0, 1)}
    kids = survey.loc[states.index, "under15_total"] / 100
    elders = 0.3675 * np.exp(-3.99 * kids)
    for st, value in KNOWN_ELDER_SHARE.items():
        elders[st] = value
    pop = states["pop_2026"]
    free = ~elders.index.isin(KNOWN_ELDER_SHARE)
    goal = TARGETS["age_60_plus_share"] * pop.sum() - (elders * pop)[~free].sum()
    elders[free] *= goal / (elders * pop)[free].sum()

    middle = np.repeat([1, 1.01, .99, .94, .87, .79, .70, .61, .53], 5)   # ages 15-59
    old = np.repeat([.34, .27, .19, .12, .08], 5)                         # ages 60-84
    age = np.zeros(len(state), dtype=np.int16)
    now = pd.Series(children)
    u15_scale = TARGETS["under_15_share"] / (survey.loc["India", "under15_total"] / 100)
    for st in states.index:
        for u in (0, 1):
            who = np.flatnonzero((state == st) & (urban == u))
            if not len(who):
                continue
            c, e = now[(st, u)] * u15_scale, elders[st]
            chance = np.concatenate([np.full(15, c / 15), middle / middle.sum() * (1 - c - e),
                                     old / old.sum() * e])
            age[who] = rng.choice(85, size=len(who), p=chance / chance.sum())
    return age


def build_people(n_people=1_000_000, seed=2026):
    """Create the sandbox population. Same seed, same people."""
    rng = np.random.default_rng(seed)
    d, states, cells = place_people(n_people)
    survey = data.survey()

    row = np.repeat(np.arange(len(cells)), cells["n"])
    n = len(row)
    where = cells["d"].to_numpy()[row]
    state = cells["state"].to_numpy(dtype=object)[row]
    urban = (cells["area"].to_numpy(dtype=object)[row] == "urban").astype(np.int8)
    female = (cells["sex"].to_numpy(dtype=object)[row] == "F").astype(np.int8)
    w = cells["stands_for"].to_numpy()[row]
    s_index = states.index.get_indexer(state)

    def coin(chance):
        return rng.random(n) < chance

    def survey_value(women, men):
        """The survey figure for this person's state, town/village and sex (0 to 1)."""
        table = np.stack([[survey.loc[states.index, f"{q}_{a}"].to_numpy() for a in ("rural", "urban")]
                          for q in (men, women)]) / 100
        return table[female, urban, s_index]

    def district_value(column):
        table = np.stack([[d[f"{a}_{x}_{column}"].to_numpy() for a in ("rural", "urban")]
                          for x in ("m", "f")])
        return table[female, urban, where]

    def against_state(values):
        """How far this person's district is above or below its state, as a score."""
        score = logit(values)
        group = s_index * 4 + urban * 2 + female
        mean = np.bincount(group, w * score) / np.maximum(np.bincount(group, w), 1e-9)
        return score - mean[group]

    age = draw_ages(rng, state, urban, survey, states)

    # --- Reading and schooling ---------------------------------------------------------------
    score = (logit(survey_value("women_literate", "men_literate"))
             + by_age(age, [(0, 1.5), (15, 1.8), (20, 1.0), (30, .1), (40, -.6), (50, -1.1),
                            (60, -1.5), (70, -1.8)]) * np.where(female, 1.15, 1)
             + 0.8 * against_state(district_value("literate")))
    for (area, sex), goal in TARGETS["literate_7_plus"].items():
        g = (urban == (area == "urban")) & (female == (sex == "F")) & (age >= 7)
        score[g] += shift_to_match(score[g], w[g], goal)
    literate = coin(sigmoid(score)) & (age >= 7)

    grad_here = against_state(d["graduate_share"].to_numpy()[where])
    adult = age >= 15
    prime = (age >= 15) & (age <= 49)
    school10 = (logit(survey_value("women_school10", "men_school10"))
                + by_age(age, [(0, -9), (16, -.4), (18, .7), (25, .4), (35, -.3), (45, -.6), (60, -1.1)])
                + 0.5 * grad_here)
    can_pass = literate & (age >= 16)
    for sex in ("M", "F"):
        g = can_pass & (female == (sex == "F"))
        fit = g & prime
        goal = TARGETS["class_10_ages_15_49"][sex] * w[prime & (female == (sex == "F"))].sum() / w[fit].sum()
        school10[g] += shift_to_match(school10[fit], w[fit], goal)
    passed_10 = can_pass & coin(sigmoid(school10))
    g = passed_10 & (age >= 21)
    grad_score = -0.3 * (age[g] >= 45) + 0.4 * urban[g] + 0.5 * grad_here[g]
    goal = TARGETS["graduate_15_plus"] * w[adult].sum() / w[g].sum()
    graduate = np.zeros(n, bool)
    graduate[g] = rng.random(g.sum()) < sigmoid(grad_score + shift_to_match(grad_score, w[g], goal))
    schooling = np.select([graduate, passed_10, literate], [3, 2, 1], 0).astype(np.int8)

    # --- Work and money ----------------------------------------------------------------------
    student = coin(by_age(age, [(0, 0), (6, .95), (15, .75), (18, .33), (22, .13), (25, .03), (30, 0)]))
    student &= literate | (age < 12)
    score = (logit(district_value("work"))
             + by_age(age, [(0, -9), (15, -1.6), (20, -.3), (25, .8), (60, -.6), (70, -1.8)]) - 3 * student)
    for sex in ("M", "F"):
        g = adult & (female == (sex == "F"))
        score[g] += shift_to_match(score[g], w[g], TARGETS["working_15_plus"][sex])
    working = adult & coin(sigmoid(score))

    total_workers = w[working].sum()
    farming = np.clip(district_value("farmer") + district_value("farm_labour"), .002, .998)
    score = logit(farming[working]) - 0.7 * (schooling[working] >= 2)
    in_farming = np.zeros(n, bool)
    in_farming[working] = rng.random(working.sum()) < sigmoid(
        score + shift_to_match(score, w[working], TARGETS["farming_share_of_workers"]))
    labour = district_value("farm_labour") / np.maximum(farming, 1e-6)
    score = logit(labour[in_farming]) - 0.5 * schooling[in_farming]
    goal = TARGETS["farm_labour_share_of_workers"] * total_workers / w[in_farming].sum()
    farm_labour = np.zeros(n, bool)
    farm_labour[in_farming] = rng.random(in_farming.sum()) < sigmoid(
        score + shift_to_match(score, w[in_farming], goal))

    other = working & ~in_farming
    score = np.array([-1.0, 0, .6, 1.5])[schooling[other]] + .5 * urban[other]
    goal = TARGETS["salaried_share_of_workers"] * total_workers / w[other].sum()
    salaried = np.zeros(n, bool)
    salaried[other] = rng.random(other.sum()) < sigmoid(score + shift_to_match(score, w[other], goal))
    rest = other & ~salaried
    score = np.array([1.0, .5, -.7, -2.5])[schooling[rest]] - .4 * urban[rest]
    goal = ((TARGETS["casual_share_of_workers"] - TARGETS["farm_labour_share_of_workers"])
            * total_workers / w[rest].sum())
    day_labour = np.zeros(n, bool)
    day_labour[rest] = rng.random(rest.sum()) < sigmoid(score + shift_to_match(score, w[rest], goal))
    self_employed = rest & ~day_labour
    score = .3 * urban[self_employed] - .5 * female[self_employed]
    goal = TARGETS["small_businesses"] / w[self_employed].sum()
    runs_business = np.zeros(n, bool)
    runs_business[self_employed] = rng.random(self_employed.sum()) < sigmoid(
        score + shift_to_match(score, w[self_employed], goal))

    WORK = ["child", "student", "homemaker", "retired or elder", "not working",
            "farmer", "farm labourer", "daily-wage worker", "salaried", "small business owner",
            "self-employed helper"]
    work = np.select(
        [in_farming & ~farm_labour, farm_labour, day_labour, salaried, runs_business, self_employed,
         student & (age >= 15), age < 15, age >= 60, (female == 1) & (age >= 18)],
        [5, 6, 7, 8, 9, 10, 1, 0, 3, 2], 4).astype(np.int8)

    spend_state = np.stack([states["mpce_rural"], states["mpce_urban"]]).astype(float)
    spend_index = np.stack([spend_state[0] / 4122, spend_state[1] / 6996])[urban, s_index]
    rich = rng.normal(size=n)  # where this person sits in the local income ladder
    schooling_push = np.array([-.35, -.1, .15, .55])[schooling]
    monthly_spend = (spend_state[urban, s_index] * PRICE_RISE_SINCE_2024
                     * np.exp(.38 * rich + .8 * schooling_push))
    for u in (0, 1):  # keep the average equal to the survey average
        for i in range(len(states)):
            g = (s_index == i) & (urban == u)
            if g.any():
                monthly_spend[g] *= (spend_state[u, i] * PRICE_RISE_SINCE_2024
                                     / np.average(monthly_spend[g], weights=w[g]))
    income = np.zeros(n)
    pay_group = np.select([salaried, farm_labour | day_labour, working], [1, 2, 3], 0)
    for code, name, spread in ((1, "salaried", .5), (2, "casual", .25), (3, "self", .6)):
        for f, sex in ((0, "M"), (1, "F")):
            g = (pay_group == code) & (female == f)
            raw = (spend_index[g] ** .6 * np.exp(spread * (.6 * rich[g] + .8 * rng.normal(size=g.sum()))
                                                 + schooling_push[g] * (code != 2)))
            income[g] = raw / np.average(raw, weights=w[g]) * MONTHLY_PAY[(name, sex)]
    # What one hour of this person's time is worth. For people without pay, a common rule in
    # transport and health studies is a part of the local daily wage. 40% is an estimate.
    casual_hour = 455 / 8 * spend_index ** .6
    hour_value = np.where(working, np.clip(income / (26 * 8), 5, None), .4 * casual_hour)

    # --- Phones, internet, payments ----------------------------------------------------------
    base = logit(survey_value("women_internet", "men_internet"))
    cell_goal = np.zeros(n)
    for f, goal in ((1, TARGETS["women_ever_internet"]), (0, TARGETS["men_ever_internet"])):
        g = prime & (female == f)
        cell_goal[female == f] = base[female == f] + shift_to_match(base[g], w[g], goal)
    # What the sandbox would have guessed for women in each state, before using the ten states
    # with a published NFHS-6 figure. The gap is a fair test of how well it guesses the others.
    g = prime & (female == 1)
    guess = np.bincount(s_index[g], w[g] * sigmoid(cell_goal[g])) / np.bincount(s_index[g], w[g])
    published = states["nfhs6_women_internet"]
    for i, value in enumerate(published):
        if value and not np.isnan(value):
            mine = (s_index == i) & (female == 1)
            cell_goal[mine] += shift_to_match(cell_goal[mine & prime], w[mine & prime], value / 100)

    push = (by_age(age, [(0, -9), (5, -1.6), (10, -.3), (15, .7), (20, .8), (30, .1), (40, -.7),
                         (50, -1.4), (60, -2.2), (70, -3.2)])
            + np.array([-1.6, 0, 1.1, 2.3])[schooling])
    cell = s_index * 4 + urban * 2 + female
    size = 4 * len(states)
    start = np.zeros(size)
    goal = np.bincount(cell[prime], (w * sigmoid(cell_goal))[prime], size)
    for _ in range(25):  # Newton's method, one unknown per state x town/village x sex
        p = sigmoid(start[cell[prime]] + push[prime])
        have = np.bincount(cell[prime], w[prime] * p, size)
        slope = np.bincount(cell[prime], w[prime] * p * (1 - p), size)
        start += np.clip((goal - have) / np.maximum(slope, 1e-9), -2, 2)
    score = start[cell] + push
    score[age < 5] = -30
    internet = coin(sigmoid(score + shift_to_match(score, w, TARGETS["internet_users"] / w.sum())))

    own_phone = internet & (age >= 13) & coin(
        np.where(female, .73, .90) + .06 * (schooling >= 2) - .12 * (age < 18))

    def tune(eligible, score, people):
        out = np.zeros(n, bool)
        shift = shift_to_match(score[eligible], w[eligible], people / w[eligible].sum())
        out[eligible] = rng.random(eligible.sum()) < sigmoid(score[eligible] + shift)
        return out

    upi = tune(internet & (age >= 15),
               .5 * (1 - female) + np.array([-1.2, 0, .5, 1.0])[schooling] + .4 * urban
               + by_age(age, [(0, 0), (20, .4), (40, 0), (60, -.8)]) - 1.5 * ~own_phone,
               TARGETS["upi_users"])
    short_video = tune(internet & (age >= 10),
                       by_age(age, [(0, .2), (15, .6), (30, .1), (45, -.5)]), TARGETS["short_video_users"])

    # --- Languages ---------------------------------------------------------------------------
    lang = data.languages()
    main_language = np.empty(n, dtype=object)
    for i, st in enumerate(states.index):
        who = np.flatnonzero(s_index == i)
        t = lang[lang["state"] == st]
        main_language[who] = rng.choice(t["language"].to_numpy(dtype=object), size=len(who),
                                        p=(t["share"] / t["share"].sum()).to_numpy())
    state_language = states["main_language"].to_numpy(dtype=object)[s_index]
    # Of people with another mother tongue, how many also know Hindi: my estimate for each state,
    # moved up or down together so that the country's total matches the target.
    hindi_share = states["hindi_known_by_others"].to_numpy(dtype=float)[s_index]
    hindi_first = main_language == "hindi"
    speaks_hindi = hindi_first | tune(
        ~hindi_first, logit(np.where(main_language == "urdu", np.maximum(hindi_share, .8), hindi_share)),
        TARGETS["hindi_speakers_share"] * w.sum() - w[hindi_first].sum())
    hindi_state = state_language == "hindi"
    speaks_state = np.where(hindi_state, speaks_hindi, (main_language == state_language) | coin(.7))
    reads_hindi = literate & speaks_hindi & coin(.97)
    reads_state = np.where(hindi_state, reads_hindi, literate & speaks_state & coin(.97))
    reads_english = tune(literate & (age >= 10),
                         np.array([-9, -2.2, 0, 2.2])[schooling] + .5 * urban,
                         TARGETS["english_readers_share"] * w.sum())

    # --- Household jobs ----------------------------------------------------------------------
    households = w.sum() / TARGETS["people_per_household"]
    grown = (age >= 18) & (age <= 75)
    paperwork = tune(grown, .7 * (1 - female) + by_age(age, [(0, 0), (30, .7), (60, 0)])
                     + np.array([-.6, 0, .4, .5])[schooling], households)
    cooks = tune(grown & (female == 1), by_age(age, [(0, -.8), (25, .6), (60, -.5)])
                 - .3 * working, households * .95)
    vehicle = tune(paperwork, .9 * rich + .4 * urban, households * TARGETS["households_with_vehicle"])
    home_help = tune(cooks, 1.6 * rich + 1.5 * urban + .5 * (schooling >= 2), TARGETS["homes_with_paid_help"])

    # --- Personality: random, not from data. It makes two similar people choose differently. --
    tech_comfort = (.8 * rng.normal(size=n) + by_age(age, [(0, .3), (35, 0), (50, -.5), (60, -1)])
                    + np.array([-.6, -.1, .3, .6])[schooling])
    trust = rng.normal(size=n)
    careful_with_money = rng.normal(size=n) - .3 * rich

    codes = states["code"].to_numpy(dtype=object)[s_index]
    number = pd.Series(np.ones(n, dtype=int)).groupby(s_index).cumsum().to_numpy()
    cat = pd.Categorical
    people = pd.DataFrame({
        "person": np.char.add(np.char.add(codes.astype(str), "-"), np.char.zfill(number.astype(str), 6)),
        "stands_for": w,
        "state": cat.from_codes(s_index, categories=list(states.index)),
        "district": cat.from_codes(where, categories=(d["district"] + ", " + d["state"]).tolist()),
        "urban": urban.astype(bool), "female": female.astype(bool), "age": age,
        "work": cat.from_codes(work, categories=WORK), "looking_for_work": (work == 4) & (age < 60),
        "schooling": schooling, "literate": literate, "student": student,
        "monthly_income": income.round(-1).astype(np.int32),
        "monthly_spend": monthly_spend.round(-1).astype(np.int32),
        "hour_value": hour_value.round(1).astype(np.float32),
        "main_language": cat(main_language),
        "speaks_state_language": speaks_state, "speaks_hindi": speaks_hindi,
        "reads_state_language": reads_state, "reads_hindi": reads_hindi, "reads_english": reads_english,
        "internet": internet, "own_smartphone": own_phone, "upi": upi, "short_video": short_video,
        "handles_paperwork": paperwork, "cooks_daily": cooks,
        "has_vehicle": vehicle, "has_home_help": home_help,
        "tech_comfort": tech_comfort.astype(np.float32), "trust": trust.astype(np.float32),
        "careful_with_money": careful_with_money.astype(np.float32),
    })
    people.attrs["women_internet_guess"] = {
        st: (float(g_), float(v)) for st, g_, v in zip(states.index, guess * 100, published)
        if v and not np.isnan(v)}
    return people


SCHOOLING_NAMES = ["cannot read", "can read, below class 10", "passed class 10", "graduate"]


def describe(p):
    """One person's profile as a sentence."""
    who = "woman" if p["female"] else "man"
    if p["age"] < 18:
        who = "girl" if p["female"] else "boy"
    place = "town" if p["urban"] else "village"
    money = f"earns ₹{p['monthly_income']:,} a month" if p["monthly_income"] else "no own income"
    phone = ("own smartphone" if p["own_smartphone"] else "shares a phone") if p["internet"] else "not online"
    return (f"{p['person']}: {who}, {p['age']}, {place} in {p['district']}. {p['work']}, "
            f"{SCHOOLING_NAMES[p['schooling']]}, speaks {p['main_language']}, {money}, {phone}"
            f"{', pays by UPI' if p['upi'] else ''}.")
