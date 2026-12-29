"""Compares the sandbox with published figures for India.

"tuned" rows were used to build the sandbox, so matching them only shows the code works.
"fair test" rows were NOT used. They show how close the sandbox gets on its own.
"""
import numpy as np
import pandas as pd

from .population import TARGETS


def compare(people):
    w = people["stands_for"].to_numpy()
    age = people["age"].to_numpy()
    female = people["female"].to_numpy()
    urban = people["urban"].to_numpy()
    net = people["internet"].to_numpy()
    adult = age >= 15

    def share(what, among):
        return 100 * w[what & among].sum() / w[among].sum()

    everyone = np.ones(len(w), bool)
    working = ~people["work"].isin(
        ["child", "student", "homemaker", "retired or elder", "not working"]).to_numpy()
    farming = people["work"].isin(["farmer", "farm labourer"]).to_numpy()
    rows = [
        ("People in India (crore)", w.sum() / 1e7, 142.59, "tuned", "Govt projection, March 2026"),
        ("Living in towns and cities (%)", share(urban, everyone), 35.8, "tuned", "estimate, 2011 to 2036 trend"),
        ("Aged under 15 (%)", share(age < 15, everyone), 23.6, "tuned", "estimate, 2021 to 2036 trend"),
        ("Can read, age 7+ (%)", share(people["literate"].to_numpy(), age >= 7), 81.1, "tuned", "PLFS 2025"),
        ("Working, age 15+ (%)", share(working, adult), 57.4, "tuned", "PLFS 2025"),
        ("Workers in farming (%)", share(farming, working), 43.0, "tuned", "PLFS 2025"),
        ("Salaried share of workers (%)", share((people["work"] == "salaried").to_numpy(), working), 23.6,
         "tuned", "PLFS 2025"),
        ("Internet users (crore)", w[net].sum() / 1e7, 95.8, "tuned", "IAMAI-Kantar 2025"),
        ("UPI users (crore)", w[people["upi"]].sum() / 1e7, 55.49, "tuned", "Finance Ministry, June 2026"),
        ("Rural share of internet users (%)", share(~urban, net), 57.0, "fair test", "IAMAI-Kantar 2025"),
        ("Used the internet, age 15+ (%)", share(net, adult), 70.0, "fair test", "CMS:T Jan-Mar 2025"),
        ("Can speak Hindi (%)", share(people["speaks_hindi"].to_numpy(), everyone), 60.0, "tuned",
         "estimate: 57.1% in the 2011 census (recalled) and rising"),
        ("Village spending per person (Rs a month, 2023-24 prices)",
         np.average(people["monthly_spend"][~urban], weights=w[~urban]) / 1.12, 4122, "fair test",
         "HCES 2023-24 (state rows partly recalled)"),
        ("Town spending per person (Rs a month, 2023-24 prices)",
         np.average(people["monthly_spend"][urban], weights=w[urban]) / 1.12, 6996, "fair test",
         "HCES 2023-24 (state rows partly recalled)"),
    ]
    for state, (guess, published) in people.attrs.get("women_internet_guess", {}).items():
        rows.append((f"Women 15-49 who ever used the internet, {state} (%)", guess, published,
                     "fair test", "NFHS-6; sandbox guess made before using this figure"))
    table = pd.DataFrame(rows, columns=["measure", "sandbox", "published", "kind", "source"])
    table["gap_percent"] = (100 * (table["sandbox"] / table["published"] - 1)).round(1)
    table["sandbox"] = table["sandbox"].round(1)
    return table


def average_state_error(people):
    """Average gap, in percentage points, on the ten states with a published figure."""
    pairs = people.attrs["women_internet_guess"].values()
    return float(np.mean([abs(a - b) for a, b in pairs]))
