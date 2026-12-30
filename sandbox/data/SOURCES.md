# Where the numbers come from

Three kinds of numbers are used. Each one below is marked.

- **File**: read from a data file that was downloaded and checked.
- **Search**: a figure quoted in a web search result. Most government sites could not be opened
  from this computer, so the original document was not read. Open the link before you rely on it.
- **Estimate** or **recalled**: worked out by me, or from general knowledge. Not looked up.

No Google Maps data is used. Google Maps needs a paid key, and its terms do not allow
copying its data in bulk. Open map data is used instead.

## The people

| What | Source | Kind |
|---|---|---|
| Village and town population, sex, reading, work in 640 districts | Census 2011, Primary Census Abstract, collected by [pigshell/india-census-2011](https://github.com/pigshell/india-census-2011) | File |
| Graduates by district | Census 2011, collected by [nishusharma1608/India-Census-2011-Analysis](https://github.com/nishusharma1608/India-Census-2011-Analysis) | File |
| Languages spoken, by state | Census 2011 table C-16, collected by [appeler/instate](https://github.com/appeler/instate) (MIT licence) | File |
| Women's internet use, schooling and age mix, by state | NFHS-5 (2019-21), collected by [pratapvardhan/NFHS-5](https://github.com/pratapvardhan/NFHS-5) (CC BY 4.0) | File |
| Population of each state in 2026 | Government projection, quoted by [populationindia.com](https://populationindia.com/states/), [globemetrics.org](https://globemetrics.org/rankings/states-by-population/) and [indiaindex](https://indiaindex.vercel.app/rankings/state-population-projections/) | Search |
| Population of Andaman and Nicobar, and Lakshadweep | Census 2011 raised by 7% | Estimate |
| Work, pay and reading in 2025 | PLFS 2025, quoted by [visionias.in](https://visionias.in/current-affairs/monthly-magazine/2026-05-22/economy/periodic-labour-force-survey-plfs-annual-report-2025). Pay from [ijfmr.com](https://www.ijfmr.com/papers/2026/1/88815.pdf) | Search |
| Small businesses, 7.92 crore | ASUSE 2025, quoted by [asianetnews.com](https://newsable.asianetnews.com/business/indias-unincorporated-sector-sees-797-growth-in-establishments-articleshow-nxmi634) | Search |
| Spending per person | HCES 2023-24, [MoSPI report](https://www.mospi.gov.in/sites/default/files/publication_reports/Final_Report_HCES_2023-24L.pdf) | Search for 14 states, **recalled** for 22 |
| Phone ownership | CMS Telecom 2025, quoted by [ruralindiaonline.org](https://ruralindiaonline.org/kn/library/resource/comprehensive-modular-survey-telecom-2025/) | Search |
| Internet users, 95.8 crore | IAMAI-Kantar 2025, quoted by [yourstory.com](https://yourstory.com/2026/01/indias-internet-user-base-crosses-950-million-2025-iamai-report) | Search |
| UPI users, 55.49 crore | Finance Ministry, June 2026, quoted by [caclubindia.com](https://www.caclubindia.com/news/upi-crosses-55-49-crore-users-in-june-2026-fy26-transactions-hit-rs-314-lakh-crore-26671.asp) | Search |
| Internet use at ages 15 to 49: women and men in India, and women in ten states | NFHS-6 (2023-24), quoted by [thequint.com](https://www.thequint.com/amp/story/opinion/nfhs-6-women-empowerment-internet-use-poor-health-data) | Search |
| Share aged 60 and over | [RBI paper on ageing](https://website.rbi.org.in/documents/d/rbi/iiidemographictransitioninindia2026) for four states | Search, estimated for the rest |
| Hindi speakers, 60% | 57.1% in the 2011 census is recalled, then raised a little | Estimate |
| Hindi known by people with another mother tongue, by state | General knowledge | Estimate |
| Main languages of Chhattisgarh and Ladakh | General knowledge. The language file did not have them | Recalled |
| Town share, share under 15, class 10, graduates, English readers, home size, vehicles, paid home help | Marked "estimate" next to each number in `india_sandbox/population.py` | Estimate |

Two sets of published population tables on GitHub (by bisect-group) were **not** used. The
tool that controls access refused them, so they were left alone.

The NFHS-6 internet figures were a starting point. The people were then moved up to match the newer count of
95.8 crore internet users. The finished people are about 14 points above NFHS-6 for women in the ten states.
`output/checks.csv` lists every gap. Spending was also used to build the people, so it is not a fair test either.

## The map

| What | Source | Kind |
|---|---|---|
| State outlines | [DataMeet India community](https://github.com/datameet/maps) (CC BY 4.0) | File |
| Major roads | [Natural Earth](https://github.com/nvkelso/natural-earth-vector) (public domain) | File |

The outlines follow the open file. They are not a statement about any border. Only major
roads are shown, and no person in the sandbox uses them to decide anything.
The 640 districts are the ones in the 2011 census. India has more today.

## Government and rules

- `government.json` and the government columns of `states.csv` are from general knowledge.
- Kerala is shown as **Keralam**, its [official name since 25 August 2026](https://www.onmanorama.com/news/kerala/2026/08/26/its-official-kerala-is-now-keralam-as-centre-notifies-name-change.html).
  Older data files still say Kerala.
- `policies.json` marks every rule as `search` or `recalled`. The links for the ones that were searched:
  [data protection rules](https://www.barandbench.com/law-firms/view-point/meity-notifies-final-digital-personal-data-protection-rules-2025),
  [Google Play rule on government information](https://support.google.com/googleplay/android-developer/answer/9514050).
  The Online Gaming Act came up in a search, but the link was not kept.
- This is a planning checklist, not legal advice.

## What people have today, and how ads behave

| What | Source | Kind |
|---|---|---|
| 95 notes on existing options for the 16 needs | `supply_evidence.csv`. 51 rows have a link. 37 are general knowledge and say so | Mixed |
| Scores of 0 to 3 for those options | `supply_scores.csv`. Two AI judgements: the builder's, and a separate reviewer's that did not see the builder's scores. No person scored them | Judgement |
| Cost of one install in India | [linkrunner.io](https://linkrunner.io/state-of-mobile-app-growth-india-2026) | Search |
| Share of installs that become paying users | [revenuecat.com](https://www.revenuecat.com/state-of-subscription-apps-2026/) | Search |
| Trouble with government paperwork | Jharkhand survey, quoted by [indiaspend.com](https://www.indiaspend.com/digital-indias-magic-wand-creates-more-problems-than-solutions-in-jharkhand-finds-survey) | Search |
| Applicants for government jobs | [Press Information Bureau](https://pib.gov.in/PressReleasePage.aspx?PRID=1845273) | Search |
| Unpaid wage cases | [Aajeevika Bureau](https://aajeevika.org/what-we-do-program/), its own figures | Search |

App stores could not be opened from here, so rival apps can be missing. **One was:** the first search missed Self
Attendance, a free app with 61 lakh downloads. A missed rival makes an idea look better than it is.

## Added after the results

On 30 December 2026, after more research on Dihaadi Diary:

- 7 notes in `supply_evidence.csv`, marked "after the test", and corrections to 2 older ones.
- `later_research.json`, which the page shows next to the idea.
- 3 checks in `what_if.py`. They use the numbers from that research.

The sources are in [step1-dihaadi-diary-research.md](../../docs/step1-dihaadi-diary-research.md). The store pages were
opened directly. The rest was read through search results. No rule, score or guess was changed.

On the same day, for the search for a paid app ([step1-paid-app-research.md](../../docs/step1-paid-app-research.md)):

| What | Source | Kind |
|---|---|---|
| 255 store pages in `paid_rivals.csv`. 175 do the job, 80 are close to it and say why they do not count | Google Play pages for India | File |
| Places in India's lists in `paid_charts.csv` | Google Play top free, Apple's top free, top earning and top paid | File |
| Reasons in unhappy reviews in `paid_unhappy.csv` | 1,239 Google Play reviews, sorted by key words. A review can give two reasons | File, sorted by a script |
| Supply scores in `paid_supply_scores.csv` | The builder and a separate AI reviewer, who did not see each other's scores. Given before the second and third search for rivals | Judgement |
| How many downloads turn into buyers | [RevenueCat](https://www.revenuecat.com/state-of-subscription-apps) | Search |
| Need and use of the four ideas in `paid_ideas.json` | My guesses, with the reason next to each | Estimate |
| Ball, air and bounce numbers in `ball_speed.py` | Ordinary textbook values. For speed lost at the bounce, sources disagree ([one says 30 to 40%](https://canberratimes.com.au/story/6037442/ask-fuzzy-howzat-for-serious-skill)), so the range is wide | Estimate |

Google's "top earning in India" list was not used, because it mixes in foreign apps.

## The guesses

How often a need comes up, what it is worth, how many people install or pay: these are guesses,
written in `concepts.json` and `assumptions.json` with a low and a high end.
They were fixed before the first full run (commit `6069e57`) and have not been changed since.

A few guesses in `india_sandbox/market.py` are single numbers with no low and high end:

- How well people who read little, or are offline, can use today's options.
- How ready each person is to install a new app.
- How much bigger a price feels to people who are careful or live on less.
- People without UPI are 0.4 times as likely to pay.
- How strongly a money, time or ease message pulls. This decides which message wins, so that result is an assumption.

`what_if.py` tests the first one. The others were not tested.
