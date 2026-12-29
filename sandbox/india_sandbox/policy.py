"""Checks an app idea against the rules in data/policies.json."""
from . import data


def check(idea, rules=None):
    """Return (allowed, rules that block it, things you must do)."""
    rules = rules or data.load_json("policies.json")["rules"]
    hits = [r for r in rules if r["applies_to"] in idea["tags"]]
    blocked = [r for r in hits if r["effect"] == "blocked"]
    must_do = [r for r in hits if r["effect"] == "must_do"]
    return not blocked, blocked, must_do
