"""Are the made-up people a fair small copy of India?"""
import numpy as np

from india_sandbox import checks, data, population


def test_every_state_is_there_and_big_enough(people):
    counts = people["state"].value_counts()
    assert len(counts) == 36
    assert counts.min() >= population.MIN_PEOPLE_PER_STATE


def test_weights_add_up_to_each_states_population(people):
    got = people.groupby("state", observed=True)["stands_for"].sum()
    want = data.states().set_index("state")["pop_2026"]
    assert np.allclose(got, want[got.index], rtol=1e-6)


def test_tuned_numbers_match_the_published_ones(people):
    table = checks.compare(people)
    tuned = table[table["kind"] == "tuned"]
    assert (tuned["gap_percent"].abs() < 3).all(), tuned


def test_numbers_that_were_not_used_for_tuning_are_close(people):
    table = checks.compare(people).set_index("measure")
    assert abs(table.loc["Rural share of internet users (%)", "gap_percent"]) < 6
    assert abs(table.loc["Used the internet, age 15+ (%)", "gap_percent"]) < 10


def test_state_check_is_made_on_the_finished_people(people):
    """The first version compared an early step instead, which hid a gap of about 14 points."""
    table = checks.compare(people)
    women = people[(people["state"] == "Bihar") & people["female"] & people["age"].between(15, 49)]
    online = 100 * np.average(women["internet"], weights=women["stands_for"])
    row = table.set_index("measure").loc["Women 15-49 who use the internet, Bihar (%)"]
    assert abs(row["sandbox"] - online) < 0.1 and row["kind"] == "known gap"
    assert 8 < checks.women_online_gap(table) < 20  # too high, and the report says so


def test_no_impossible_people(people):
    p = people
    assert not (p["internet"] & (p["age"] < 5)).any()
    assert not (p["own_smartphone"] & ~p["internet"]).any()
    assert not (p["upi"] & ~p["internet"]).any()
    assert not ((p["schooling"] >= 2) & ~p["literate"]).any()
    assert not ((p["schooling"] == 3) & (p["age"] < 21)).any()
    assert not ((p["work"] != "child") & (p["age"] < 15)).any()
    assert (p.loc[p["work"] == "homemaker", "female"]).all()
    assert (p["monthly_spend"] > 0).all()
    assert not (p["reads_hindi"] & ~p["speaks_hindi"]).any()


def test_each_person_has_their_own_id_and_is_different(people):
    assert people["person"].is_unique
    assert len(people.drop(columns="person").drop_duplicates()) == len(people)


def test_same_seed_gives_the_same_people():
    a = population.build_people(150_000, seed=5)
    b = population.build_people(150_000, seed=5)
    c = population.build_people(150_000, seed=6)
    assert a.equals(b)
    assert not a.equals(c)


def test_profile_reads_as_a_sentence(people):
    text = population.describe(people.iloc[1234])
    assert text.startswith(people.iloc[1234]["person"]) and text.endswith(".")
