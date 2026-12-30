# India sandbox

A test bed for app ideas. It holds 10 lakh made-up people spread over India's 36 states and
union territories. Each person has their own age, home, work, languages, schooling, income
and phone. Each one decides alone whether they need an app idea, whether something already
serves them, and whether they would install it and pay.

**It cannot prove that a real person will pay, or that no rival exists.** It shows which question to ask
first. One of 16 ideas passed, and a closer search for rivals then stopped it. So look for rivals before
you trust a pass.

The results are written up in [docs/step1-sandbox-results.md](../docs/step1-sandbox-results.md), and the later
research in [docs/step1-dihaadi-diary-research.md](../docs/step1-dihaadi-diary-research.md). The search for an app that
people pay for is in [docs/step1-paid-app-research.md](../docs/step1-paid-app-research.md).

## See it

Open `explorer/index.html` in a browser. Nothing to install.

## Run it yourself

You need Python 3.10 or newer. In a terminal, from this folder:

```bash
python -m venv .venv
```

```bash
source .venv/bin/activate
```

On Windows, use `.venv\Scripts\activate` instead.

```bash
pip install -r requirements.txt
```

```bash
python -m india_sandbox.run
```

It takes about half a minute and writes new tables to `output/` and new data for the map page.
The same settings always give the same result.

## Try your own numbers

1. Open `data/assumptions.json` or `data/concepts.json`.
2. Change a low or a high guess.
3. Run it again and see what moves.

To see how the answer changes in eight "what if" cases, such as cheaper ads or fewer people online:

```bash
python -m india_sandbox.what_if
```

To count the rivals of the four paid ideas again and test them (about fifteen seconds):

```bash
python -m india_sandbox.paid
```

To test how exact a phone can be at bowling speed, with made-up balls:

```bash
python -m india_sandbox.ball_speed
```

To add an app idea, copy one block in `concepts.json`, give it a new `id`, then add its three
messages to `ads.json` and its scores to `supply_scores.csv`.

If you change a guess *after* seeing a result, write down that you did. It is very easy to
fool yourself by adjusting numbers until your favourite idea wins.

## What is in here

| File | What it does |
|---|---|
| `DECISION_RULE.md` | How an idea passes or fails. Written before the first run |
| `india_sandbox/population.py` | Builds the people |
| `india_sandbox/checks.py` | Compares them with published figures for India |
| `india_sandbox/policy.py` | Checks each idea against the rules in `policies.json` |
| `india_sandbox/market.py` | How a person decides, and how the ads are tested |
| `india_sandbox/runs.py` | Repeats the test 1,200 times with different guesses |
| `india_sandbox/run.py` | Runs everything and writes the results |
| `india_sandbox/what_if.py` | Asks "what if this guess is wrong?" and writes `output/what_if.csv` |
| `india_sandbox/export.py` | Writes the data for the map page |
| `PAID_RULE.md` | How a paid idea is chosen. Added later, for a new question |
| `india_sandbox/paid.py` | Counts rivals, gives points, and tests the four paid ideas. Writes `output/paid.csv` |
| `india_sandbox/ball_speed.py` | Tests how exact a phone can be at bowling speed. Writes `output/ball_speed.csv` |
| `data/paid_*` | The rivals, store lists, complaints, scores and guesses behind the paid ideas |
| `explorer/index.html` | The map page |
| `data/SOURCES.md` | Where every number comes from, and which ones are guesses |
| `data/later_research.json` | What was found after the results. The page shows it, the test does not use it |
| `output/sample_people.csv` | 12 people from every state, with all their decisions |
| `tests/` | Automatic checks. Run them with `python -m pytest` |

## Good to know

- The people are software that follows rules. They are not chatbots. A chatbot asked to play
  "a farmer from Bihar" mostly repeats what it has read, and running one for 10 lakh people
  would cost a lot of money.
- No profile is a real person. Religion and caste are left out on purpose.
- Each made-up person stands for many real people. The `stands_for` column says how many.
