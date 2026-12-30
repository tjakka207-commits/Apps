# Step 1: What the India sandbox says

**The goal behind the goal:** not a copy of India for its own sake, but not spending months
building an app that nobody needs.

## The answer

1. **The sandbox cannot pick a winner. It shows which question to ask.** Only two ideas clearly have no
   demand gap: Mandi Bolo and Bharti Alert.
2. **One of 16 ideas passed all four tests: Dihaadi Diary**, a daily-wage worker's own record of days
   worked and money still owed. **It was dropped later.** Free apps already offer this, and the
   biggest has 61 lakh downloads. My first search missed them. Read
   [what the research found](step1-dihaadi-diary-research.md).
3. **No idea earns back paid ads.** This held in more than 99% of the repeats. The best one, Interview
   English, gets back about ₹10 for every ₹100. Dihaadi Diary gets back about ₹1.7 and is 11th of the 16.
4. **Shaadi Loop cannot be judged here.** I told you earlier that you were right and it has no demand gap.
   That was too strong. See [below](#shaadi-loop).

**Next step:** for any other idea, look for rivals first. The
[10-person test](step1-ten-person-test.md) for Dihaadi Diary is on hold.

## What was built

- 10 lakh made-up people in 36 states and union territories and 640 districts. Each has their own
  age, home, work, languages, schooling, income and phone.
- Each one goes through five questions alone: Do I need this? Does something already serve me?
  Do I have a smartphone? Would I install it? Is it worth the price?
- The government structure, 15 rules that apps must follow, and a map with states and major roads.
- They are software agents that follow rules, not chatbots. A chatbot playing "a farmer from Bihar"
  mostly repeats what it has read.
- Google Maps was not used. It needs a paid key, and its terms do not allow copying its data in bulk.
  The map uses open data instead.

You can look around in `sandbox/explorer/index.html`: pick a state, meet its people, compare the ideas.

## How the test was kept fair

- **The rule came first.** How an idea passes was written down before any result
  ([DECISION_RULE.md](../sandbox/DECISION_RULE.md)), and the git history shows the order.
- **Two scorers.** How well today's options serve each need was scored twice, separately: by me, and by a
  reviewer who did not see my scores. Both are AI, so they can share the same blind spots. 35 of 64
  scores were the same.
- **1,200 repeats.** Most guesses have a low and a high end, and each repeat picks different values. A
  result that only works for one lucky guess shows up as weak. The repeats do **not** catch a wrong score.
  That is what the one-point test further down is for.
- **An outside check.** A separate AI reviewer tried to break the finished work, three times, and found real
  mistakes. The last section says what changed.

## All 16 ideas

An idea passes if it is legal, saves people time or money (or raises what they can earn), can be
built by you alone, and leaves more people without a good option than with one.

| App idea | Left without a good option | Money back per ₹100 of ads | Most it could earn in a year | Result |
|---|---|---|---|---|
| Dihaadi Diary | 61% | ₹1.7 | ₹1.5 crore | **Passed all four. Dropped later:** free apps already offer this |
| OPD Token | 65% | ₹1.9 | ₹4.7 crore | Fails: every hospital has to agree |
| Yojana Khojo | 50% | ₹3.9 | ₹7.0 crore | Close: fails, but one point could change it |
| Expiry Yaad | 49% | ₹3.7 | ₹5.2 crore | Close: fails, but one point could change it |
| Order Likho | 46% | ₹5.1 | ₹5.3 crore | Close: fails, but one point could change it |
| Interview English | 43% | ₹10 | ₹13.4 crore | Fails: most people are already served |
| Form Bharo | 42% | ₹2.5 | ₹2.5 crore | Close: fails, but one point could change it |
| Kaagaz Saathi | 41% | ₹3.8 | ₹6.1 crore | Fails: most people are already served |
| Maa-Papa Care | 39% | ₹4.7 | ₹10.1 crore | Close: fails, but one point could change it |
| Shagun Khata | 36% | ₹0.6 | ₹1.1 crore | Fails: most people are already served |
| Chitthi Samjho | 35% | ₹1.3 | ₹2.4 crore | Fails: most people are already served |
| Aaj Kya Banaun | 35% | ₹5.0 | ₹4.8 crore | Fails: most people are already served |
| Ghar Hisaab | 34% | ₹0.7 | ₹40 lakh | Fails: most people are already served |
| Mandi Bolo | 30% | ₹2.7 | ₹2.4 crore | **Fails clearly:** most people are already served |
| Bharti Alert | 28% | ₹0.9 | ₹85 lakh | **Fails clearly:** most people are already served |
| Shaadi Loop | 16% | ₹0.1 | ₹26 lakh | Cannot be judged here: it is for fun |

The first two number columns are the middle values of the 1,200 repeats. "Most it could earn" comes from
one run with the middle value of every guess. It is a ceiling: it assumes the app reaches every left-out
smartphone owner in India, which no app does. It is after GST and the store's share. It was worked out
after the run and is not part of the rule.

**The pattern:** in this test, the ideas people would pay most for are crowded, and the one that passes
has users with little money to spend.

## How easily these answers tip

Each kind of option (government, Google and AI, small apps, a notebook or helper) got a score from 0 to 3.
I changed one score by one point and looked at the answer on demand again. If an idea then passes in 45%
to 55% of the repeats, I call it a coin toss.

- One point from **one** scorer changes 7 of the 16 answers, or makes them a coin toss. Dihaadi Diary is
  one of them: it drops from 92% to 47%.
- One point from **both** scorers does that to 13 of the 16. Dihaadi Diary then drops to 4%.
- In 12 of those 13, the score for "a notebook or a helper" is enough to do it.
- Only Mandi Bolo and Bharti Alert fail clearly either way. (Shaadi Loop does too, but see [below](#shaadi-loop).)

For Dihaadi Diary, this is how often it passes if a notebook or a helper really serves this many workers well:

| Of every 100 workers who need a record | Passes in |
|---|---|
| 30 | 99% of repeats |
| 35 | 95% |
| 40 | 86% |
| 45 | 54% |
| 50 | 0% |

It passes in 92% of the repeats in the main test. **That is not a 92% chance that the idea is good.** It only
means it passes 92% of the time if both AI scorers are right about the notebook. Later I found one real count,
from the USA: 64 of 100 day labourers write their days down. If that serves them well, the idea never passes.

## Dihaadi Diary, up close

**In real money.** About ₹30 lakh of ads would bring 1 lakh installs. About 350 of those people would pay
₹199 for a year. After GST and the store's share, that is about ₹50,000. So this app cannot grow through
ads. It would have to spread from worker to worker, or someone else would have to pay.

**Other apps.** What I first wrote here was wrong. I said I had found no app where a worker keeps their own
record. There are several, and they are free. The biggest,
[Self Attendance](https://play.google.com/store/apps/details?id=saurabhrao.selfattendance&hl=en_IN), has
61 lakh downloads. My first three searches had found only apps made for the employer or contractor:
[WorkPe](https://play.google.com/store/apps/details?id=com.msm.WorkPe),
[Labor Khata](https://chrome-stats.com/d/com.laborkhata.app),
[Hajri Register](https://www.hajriregister.com/),
[Mustterr](https://chrome-stats.com/d/com.sitehisab.app).
[HajariBook](https://hajaribook.com/attendance-app-for-workers) has a free app for workers, but it shows
the contractor's record.

**It has been tried in the United States.** [Jornalero](https://www.ilr.cornell.edu/worker-institute/news/new-smartphone-app-helps-day-laborers-report-abuse-fight-wage-theft)
(2016) let day labourers record their hours and report unpaid wages. Two things to learn from it:

- Worker groups and unions paid for it, not the workers.
- An early article says [about 100 people](https://www.artsy.net/article/artsy-editorial-this-artist-designed-app-helps-day-laborers-fight-wage-theft)
  had downloaded it. The same New York worker group later helped build
  [¡Reclamo!](https://nextcity.org/forefront/view/a-new-digital-legal-tool-helps-immigrant-workers-reclaim-their-stolen-wages),
  a tool that helps file the claim. Its makers say it filed over $1 million of claims in six months.

That raised a question: do workers want the record, or help getting the money back? No study I found asked them.
Getting the money back looks like the harder part.

## Shaadi Loop

This test cannot judge a story game fairly, for two reasons:

- The rule only passes apps that save time or money. You asked for a shortcut, convenience and
  productivity, so fun alone never passes.
- What counts as a rival decides the answer. Counting YouTube and every free game, 84% of the people who
  want a story or game are already served. Counting only playable Hindi story games, 79% would be left
  out if few such games exist. That is a trial score. Nobody has counted those games.

One thing stays the same both ways: ads would bring back less than ₹1 for every ₹100. The fair test is the
10-person story test in [step1-concept-and-demand-test.md](step1-concept-and-demand-test.md).

## Ads

Three messages were tried for each idea, in four formats.

- **The state's own language matters most.** Across all 16 ideas, an ad in the state's language earns
  about 3 times what English text does. Video and text in that language are close (₹3.85 and ₹3.61 per ₹100).
- **Reach.** English alone reaches 23% of adult smartphone owners. Adding Hindi takes that to 63% in
  text and 69% by voice. Ten languages reach 88% in text and 96% by voice.
- **No wording was tested on anyone.** The money message comes first for 14 of 16 ideas because I assumed
  that people react more to money when an idea saves money. That is an assumption, not a finding.
- **Ads do not pay for themselves** when an install costs ₹10 to ₹60, the range used here. If installs
  cost only ₹3 to ₹15, some idea earns back its ads in about 1 of 5 repeats. For Dihaadi Diary it would
  still be about ₹6 per ₹100.

I said earlier that English and Hindi together reach about 70%. That was too high, because I had
too many Hindi speakers in the first version. The corrected figure is 63% in text.

## How close the sandbox is to India

- **Two figures it was not tuned to match:** 59% of internet users are in villages (published: 57%), and
  75% of people over 15 use the internet (published: 70%, so it is a little high).
- **Too many people are online here.** For women aged 15 to 49 it is 82%, against 64% in the government's
  2023-24 health survey. For men it is 92% against 81%. In ten states with a published figure for women, the
  sandbox is about 14 points too high on average. It follows a newer count of internet users, so part of
  the gap may be real growth.
- With the survey's lower level instead, fewer people are left out of Dihaadi Diary (77 lakh instead of
  1.1 crore), but it is still the only idea that passes.
- Spending in 22 states is from memory, not looked up. Every such number is marked in
  [SOURCES.md](../sandbox/data/SOURCES.md).

## What it cannot tell you

- **Whether a real person will pay.** The mix of people comes from surveys. How they decide is my guess.
- **That 36 states agree separately.** For most ideas the same score for today's options is used in
  every state, so the states pass or fail together.
- **How fast an idea spreads for free.** Only paid ads and one year of payment are counted.
- **That no rival exists.** My first search missed an app with 61 lakh downloads. The other 15 ideas may have
  missed rivals too, and a missed rival makes an idea look better than it is.
- It is not a carbon copy of India. No computer holds one.

## What was changed, and when

- **Before the first full run:** two guesses were corrected (how sharply people react to price, and how
  much Kaagaz Saathi saves), and the number of Hindi speakers was brought down to match the census.
- **After it:** no rule, guess or score was changed, and no idea changed from pass to fail or back.
- **After two rounds with the outside reviewer:**
  - An earlier version said internet use was "off by 5 points on average". That described an early step, not
    the finished people. It is now measured on the finished people, and the gap is about 14 points.
  - The one-point test, the notebook table and the what-ifs were added. The one-point test first counted only
    clear flips. It now also counts coin tosses, which raised the counts from 5 and 12 to 7 and 13.
  - The pass marks for the ten talks were rewritten. The old ones would have rejected a good idea about 6 times in 10.
  - The code now counts an app that only saves money as useful, as the written rule says. Before, it needed
    to save time too. No result changed.
  - Kerala is now shown as Keralam, its official name since August 2026.
- **On 30 December 2026, after more research on Dihaadi Diary:** the text about rivals was corrected here, on the
  map page and in the notes. Seven notes and three what-ifs were added. No rule, guess, score or main result was changed.
