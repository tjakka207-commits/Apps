# Step 1: What the India sandbox says

**The goal behind the goal:** not a copy of India for its own sake, but not spending months
building an app that nobody needs.

## The answer

1. **Shaadi Loop has no demand gap.** About 84% of the smartphone owners who want a story or
   game on their phone already have a good free one. You were right about that.
2. **Dihaadi Diary is the only one of 16 ideas that passes all four tests.** It is a daily-wage
   worker's own record of days worked and money still owed. About 61% of the smartphone owners
   who need it have no good option.
3. **No idea earns back paid ads.** The best one, Interview English, gets back about ₹10 for
   every ₹100 spent. Dihaadi Diary gets back about ₹1.70. An app like this has to grow for free,
   from worker to worker.
4. **The result hangs on one thing nobody has measured:** is a notebook already good enough?
   If it is, Dihaadi Diary fails.

**Next step:** ask 10 daily-wage workers. It costs nothing and takes a week. The plan is in
[step1-ten-person-test.md](step1-ten-person-test.md).

## What was built

- 10 lakh made-up people in 36 states and union territories and 640 districts. Each has their own
  age, home, work, languages, schooling, income and phone.
- Each one goes through five questions alone: Do I need this? Does something already serve me?
  Do I have a smartphone? Would I install it? Is it worth the price?
- The government structure, 15 rules that apps must follow, and a map with states and major roads.
- They are software agents that follow rules, not chatbots. A chatbot playing "a farmer from Bihar"
  mostly repeats what it has read.

You can look around in `sandbox/explorer/index.html`: pick a state, meet its people, compare the ideas.

## How the test was kept fair

Two methods are borrowed from medicine, one from public health.

- **The rule came first.** How an idea passes was written down before any result
  ([DECISION_RULE.md](../sandbox/DECISION_RULE.md)), and the git history shows the order.
- **Two scorers.** How well today's options serve each need was scored by me and, separately, by an
  independent reviewer who did not see my scores. 35 of 64 scores were the same and 63 were within
  one step.
- **Made-up people built from real shares**, as health planners do.
- **1,200 repeats.** Every guess has a low and a high end. Each repeat picks different values, so a
  result that only works for one lucky guess shows up as weak.

## All 16 ideas

An idea passes if it is legal, saves people time or money (or raises what they can earn), can be
built by you alone, and leaves more people without a good option than with one.

| App idea | Left without a good option | Money back per ₹100 of ads | Most it could earn in a year | Result |
|---|---|---|---|---|
| Dihaadi Diary | 61% | ₹1.7 | ₹1.5 crore | **Passes all four** |
| OPD Token | 65% | ₹1.9 | ₹4.7 crore | Fails: every hospital has to agree |
| Yojana Khojo | 50% | ₹3.9 | ₹7.0 crore | Just misses (49% of runs) |
| Expiry Yaad | 49% | ₹3.7 | ₹5.2 crore | Just misses (43% of runs) |
| Order Likho | 46% | ₹5.1 | ₹5.3 crore | Fails: most people are already served |
| Interview English | 43% | ₹10 | ₹13.4 crore | Fails: most people are already served |
| Form Bharo | 42% | ₹2.5 | ₹2.5 crore | Fails: most people are already served |
| Kaagaz Saathi | 41% | ₹3.8 | ₹6.1 crore | Fails: most people are already served |
| Maa-Papa Care | 39% | ₹4.7 | ₹10.1 crore | Fails: most people are already served |
| Shagun Khata | 36% | ₹0.6 | ₹1.1 crore | Fails: most people are already served |
| Chitthi Samjho | 35% | ₹1.3 | ₹2.4 crore | Fails: most people are already served |
| Aaj Kya Banaun | 35% | ₹5.0 | ₹4.8 crore | Fails: most people are already served |
| Ghar Hisaab | 34% | ₹0.7 | ₹40 lakh | Fails: most people are already served |
| Mandi Bolo | 30% | ₹2.7 | ₹2.4 crore | Fails: most people are already served |
| Bharti Alert | 28% | ₹0.9 | ₹85 lakh | Fails: most people are already served |
| Shaadi Loop | 16% | ₹0.1 | ₹26 lakh | Fails: fun only, and well served |

These are the middle values of the 1,200 repeats. "Most it could earn" is a ceiling: it assumes the
app reaches every left-out smartphone owner in India, which no app does. It is after GST and the
store's share. It was worked out after the run and is not part of the rule.

**The pattern:** the ideas people would pay most for are crowded, and the idea with a real gap has
users with little money to spend. That is the choice in front of you.

## Ads

Three messages were tried for each idea, in four formats.

- **Language matters most.** A short spoken video in the state's own language earns about 3 times
  what English text does, across all 16 ideas. English alone reaches 23% of adult smartphone owners.
  Adding Hindi takes that to 63% in text and 69% by voice. Ten languages reach 88% in text and 96%
  by voice.
- **The money message came first for 14 of 16 ideas.** For Dihaadi Diary it is: "26 days worked,
  22 days paid? Keep your own proof." This part is weak, because it rests on my guess about what
  moves people.
- **Still, no ad pays for itself.** In more than 99% of the repeats, no idea earned back what its
  ads cost. For Dihaadi Diary, about 1 in 290 people who install would pay ₹199 a year.

I said earlier that English and Hindi together reach about 70%. That was too high, because I had
too many Hindi speakers in the first version. The corrected figure is 63% in text.

## What could sink Dihaadi Diary

It passes in 92% of the repeats. This is how often it would still pass if one kind of existing option
were one step better than both scorers think:

| If this were better | Still passes in |
|---|---|
| Government services | 79% of repeats |
| Google, WhatsApp or AI | 63% |
| Small apps | 63% |
| **A notebook, the contractor's register, or a helper** | **4%** |

About 85% of the workers who already have a good option rely on that last one. So the rival is a
notebook, not another app. A second, deeper search found many attendance apps, but every one is set
up by the employer or contractor. None was found where a worker keeps their own record.

## How close the sandbox is to India

- Figures it was **not** tuned to match: 59% of internet users are in villages (published: 57%), and
  75% of people over 15 use the internet (published: 70%, so it is a little high).
- State by state it is rougher. For women who have ever used the internet, it is off by 5
  percentage points on average in the ten states with a published figure. Bihar is 9 too low.
- Spending in 22 states is from memory, not looked up. Every such number is marked in
  [SOURCES.md](../sandbox/data/SOURCES.md).

## What it cannot tell you

- **Whether a real person will pay.** The mix of people is measured. How they decide is my guess.
- **That 36 states agree separately.** For most ideas the same score for today's options is used in
  every state, so the states pass or fail together.
- **How fast an idea spreads for free.** Only paid ads and one year of payment are counted.
- **That no rival exists.** App stores were not searched directly.
- It is not a carbon copy of India. No computer holds one.

## What was changed, and when

- Before the first full run: two guesses were corrected (how sharply people react to price, and how
  much Kaagaz Saathi saves), and the number of Hindi speakers was brought down to match the census.
- After it: no rule and no guess was changed. Added later: the table on what could sink the winner,
  the ceiling column, and the second search for its rivals.
