import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from india_sandbox import data, market, population  # noqa: E402


@pytest.fixture(scope="session")
def people():
    return population.build_people(200_000, seed=2026)


@pytest.fixture(scope="session")
def crowd(people):
    return market.Crowd(people, data.states())


@pytest.fixture(scope="session")
def settings():
    return data.load_json("assumptions.json")


@pytest.fixture(scope="session")
def ideas():
    return {i["id"]: i for i in data.load_json("concepts.json")["ideas"]}
