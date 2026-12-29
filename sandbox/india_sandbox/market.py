"""How each person in the sandbox reacts to each app idea.

Every person goes through the same steps, using their own profile:

    1. Do I have this need this year?
    2. Does something I already use take care of it?
    3. Do I have a smartphone of my own?
    4. Would I install a new app for it?
    5. Is it worth the price to me?

Steps 1, 2, 4 and 5 use guesses (data/concepts.json, data/assumptions.json). The person's
profile behind each step comes from the census and surveys.
"""
import numpy as np

OPTIONS = ["government", "big_tech", "apps", "offline"]
FORMATS = ["English text", "Hindi text", "State-language text", "State-language video"]
OUTCOMES = ["No need this year", "Already has a good option", "No smartphone of their own",
            "Would not install a new app", "Would use it, but not pay", "Would pay"]


def is_wide(r):
    return r[0] > 0 and r[1] >= 4 * r[0]


def middle(r):
    return float(np.sqrt(r[0] * r[1])) if is_wide(r) else (r[0] + r[1]) / 2


def draw(rng, r, n):
    """n random values between the low and the high guess."""
    if is_wide(r):
        return np.exp(rng.uniform(np.log(r[0]), np.log(r[1]), n))
    return rng.uniform(r[0], r[1], n)


def match(people, rule):
    """True for everyone who fits a rule such as {"age": [17, 35], "work": ["farmer"]}."""
    mask = np.ones(len(people), bool)
    for column, want in rule.items():
        values = people[column]
        if isinstance(want, bool):
            mask &= (values == want).to_numpy()
        elif isinstance(want[0], str):
            mask &= values.isin(want).to_numpy()
        else:
            mask &= values.between(want[0], want[1]).to_numpy()
    return mask


class Crowd:
    """The people table as plain arrays, prepared once so that each test is fast."""

    def __init__(self, people, states):
        def col(name):
            return people[name].to_numpy()

        self.people = people
        self.w = col("stands_for")
        self.state = people["state"].cat.codes.to_numpy().astype(np.int64)
        self.state_names = list(people["state"].cat.categories)
        self.whatsapp_level = states.set_index("state").loc[
            self.state_names, "whatsapp_services_level"].to_numpy()
        self.phone, self.net, self.upi = col("own_smartphone"), col("internet"), col("upi")
        self.hour_value = col("hour_value").astype(float)
        reads = col("reads_hindi") | col("reads_english")
        literate = col("literate")
        # How well each person can use each kind of existing option: 0 not at all, 1 fully.
        self.access = np.stack([
            np.where(self.net & literate, 1.0, 0.5),                               # government
            np.select([~self.net, reads, literate], [0, 1, 0.7], 0.4),             # big tech, AI
            np.select([~self.phone, reads, literate], [0, 1, 0.6], 0.2),           # small apps
            np.ones(len(people)),                                                  # offline help
        ])
        self.understands = np.stack([col("reads_english"), col("reads_hindi"),
                                     col("reads_state_language"), col("speaks_state_language")])
        self.watches_video = col("short_video")
        # Chance that this person installs a new app when it meets a need.
        self.open = 1 / (1 + np.exp(-(1.2 + 0.9 * col("tech_comfort") + 0.5 * col("trust"))))
        # The same price feels bigger to people who are careful or who live on less.
        self.price_feel = (np.exp(0.3 * col("careful_with_money"))
                           * np.sqrt(5700 / np.maximum(col("monthly_spend"), 500)))

    def cover_by_state(self, idea_id, scores, table):
        """Turn four 0-3 scores into shares served, for each state (4 x 36). table[score] = share."""
        cover = np.repeat(np.array([table[int(s)] for s in scores], float)[:, None],
                          len(self.state_names), axis=1)
        if idea_id == "kaagaz_saathi":  # some states already run these services on WhatsApp
            better = np.array([table[max(int(scores[0]), int(level))] for level in self.whatsapp_level])
            cover[0] = better
        return cover


def left_out(cover, access):
    """Chance that none of the four kinds of option serves the person."""
    return np.prod(1 - cover * access, axis=0)


def yearly_value(idea, hour_value, uses, hours, rupees, time_share):
    """Rupees a year the app is worth to a person: (time part, money part)."""
    return uses * hours * hour_value * time_share, uses * rupees


def pay_chance(value, price, price_feel, upi, most_pay, pickiness):
    v = np.power(np.maximum(value, 1e-6), pickiness)
    p = np.power(price * price_feel, pickiness)
    return most_pay * v / (v + p) * np.where(upi, 1.0, 0.4)


def keep_from(price, settings):
    """What the maker keeps from one sale after GST and the store's share."""
    return price / (1 + settings["gst"]) * (1 - settings["store_share"])


def middle_guesses(idea, settings):
    g = {k: middle(idea[k]) for k in ("need_share", "uses_per_year", "hours_saved", "rupees_per_use")}
    g.update({k: middle(v["range"]) for k, v in settings.items() if isinstance(v, dict) and "range" in v})
    return g


def middle_cover(crowd, idea, all_scores, settings):
    """Share served by each kind of option in each state, using the middle guesses and the
    average of the scorers."""
    table = [middle(settings["score_means"][str(s)]) for s in range(4)]
    return np.mean([crowd.cover_by_state(idea["id"], scores, table) for scores in all_scores], axis=0)


def best_price(crowd, idea, cover, settings):
    """The price that earns most per install, using the middle guesses."""
    g = middle_guesses(idea, settings)
    i = np.flatnonzero(match(crowd.people, idea["who"]) & crowd.phone)
    unserved = left_out(cover[:, crowd.state[i]], crowd.access[:, i])
    time_part, money_part = yearly_value(idea, crowd.hour_value[i], g["uses_per_year"], g["hours_saved"],
                                         g["rupees_per_use"], g["time_people_pay_for"])
    weight = crowd.w[i] * crowd.open[i] * unserved
    earn = [keep_from(p, settings) * np.average(
        pay_chance(time_part + money_part, p, crowd.price_feel[i], crowd.upi[i],
                   g["most_who_ever_pay"], g["price_pickiness"]), weights=weight)
            for p in settings["prices"]]
    return settings["prices"][int(np.argmax(earn))]


def decide(crowd, idea, cover, settings, rng, price):
    """Let every person decide for themselves. Returns an outcome number per person, and which
    existing option (0-3) serves them, or -1."""
    n = len(crowd.w)
    g = middle_guesses(idea, settings)
    outcome = np.zeros(n, np.int8)
    served_by = np.full(n, -1, np.int8)
    i = np.flatnonzero(match(crowd.people, idea["who"]))
    i = i[rng.random(len(i)) < g["need_share"]]

    tries = rng.random((4, len(i))) < cover[:, crowd.state[i]] * crowd.access[:, i]
    has_option = tries.any(axis=0)
    served_by[i[has_option]] = np.argmax(tries[:, has_option], axis=0)

    time_part, money_part = yearly_value(idea, crowd.hour_value[i], g["uses_per_year"], g["hours_saved"],
                                         g["rupees_per_use"], g["time_people_pay_for"])
    pays = rng.random(len(i)) < pay_chance(time_part + money_part, price, crowd.price_feel[i],
                                           crowd.upi[i], g["most_who_ever_pay"], g["price_pickiness"])
    installs = rng.random(len(i)) < crowd.open[i]
    outcome[i] = np.select([has_option, ~crowd.phone[i], ~installs, ~pays], [1, 2, 3, 4], 5)
    return outcome, served_by


def try_ads(crowd, idea, cover, settings, price):
    """Show each message in each format to the idea's audience, using the middle guesses."""
    g = middle_guesses(idea, settings)
    who = match(crowd.people, idea["who"])
    i = np.flatnonzero(match(crowd.people, idea["audience"]) & crowd.phone)
    fits = who[i]
    unserved = left_out(cover[:, crowd.state[i]], crowd.access[:, i])
    wants = fits * g["need_share"] * unserved
    time_part, money_part = yearly_value(idea, crowd.hour_value[i], g["uses_per_year"], g["hours_saved"],
                                         g["rupees_per_use"], g["time_people_pay_for"])
    pays = pay_chance(time_part + money_part, price, crowd.price_feel[i], crowd.upi[i],
                      g["most_who_ever_pay"], g["price_pickiness"])
    time_led = time_part / np.maximum(time_part + money_part, 1e-9)
    appeal = {"time": 0.7 + 0.6 * time_led, "money": 1.3 - 0.6 * time_led, "ease": np.ones(len(i))}
    views = crowd.w[i] * (1 + (g["ad_aim"] - 1) * fits)
    rows = []
    for f, name in enumerate(FORMATS):
        shown = views * crowd.watches_video[i] if f == 3 else views
        for angle, pull in appeal.items():
            react = shown * crowd.understands[f, i] * crowd.open[i] * pull
            installs = react * (wants + g["curious_clicks"] * (1 - wants))
            buyers = react * wants * pays
            rows.append({"idea": idea["id"], "format": name, "message": angle,
                         "understood_by": (crowd.w[i] * crowd.understands[f, i]
                                           * (crowd.watches_video[i] if f == 3 else 1)).sum()
                         / (crowd.w[i] * (crowd.watches_video[i] if f == 3 else 1)).sum(),
                         "people_reachable": (crowd.w[i] * (crowd.watches_video[i] if f == 3 else 1)
                                              * crowd.understands[f, i]).sum(),
                         "reaction": installs.sum() / shown.sum(),
                         "buyers_per_install": buyers.sum() / installs.sum(),
                         "earned_per_install": keep_from(price, settings) * buyers.sum() / installs.sum()})
    return rows
