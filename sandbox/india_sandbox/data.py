"""Loads the tables in sandbox/data/."""
import json
from pathlib import Path

import pandas as pd

DATA = Path(__file__).resolve().parents[1] / "data"
OUTPUT = Path(__file__).resolve().parents[1] / "output"


def states():
    return pd.read_csv(DATA / "states.csv", keep_default_na=False,
                       converters={"nfhs6_women_internet": lambda t: float(t) if t else None})


def districts():
    return pd.read_csv(DATA / "districts.csv")


def survey():
    return pd.read_csv(DATA / "state_survey.csv").set_index("state")


def languages():
    return pd.read_csv(DATA / "state_languages.csv")


def load_json(name):
    with open(DATA / name, encoding="utf-8") as f:
        return json.load(f)
