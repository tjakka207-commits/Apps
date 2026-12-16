# Step 1: Concept and Demand Test — "Shaadi Loop" (working title)

Status: DRAFT. Every claim marked (hypothesis) is untested. Step 1 is finished only when the demand test below passes.

## 1. Idea in one sentence
A free-to-start, offline, Hinglish story game for phones: you relive a 3-day Indian wedding in a time loop, questioning relatives and making choices, to find out what is really going on before the wedding falls apart.

## 2. Why this space (Blue Ocean check)
What research found (YouTube titles/snippets plus web reports; not verified in the app stores yet):
- Indian wedding games found were dress-up or ritual games. No wedding mystery found.
- No India-set time-loop game found.
- No Hindi/Hinglish choice-based episodic story game made in India found.
- Indian horror and mythology-action games are crowded, so we avoid them.
- Hindi short-drama apps (Kuku TV, ReelSaga, Shortical, etc.) are the closest rival for non-gamer attention.
- Players' titles repeat "OFFLINE", "free", "no ads".
- India non-real-money games were about $1.5B in 2025 (Lumikai), but in-app spending per user is low, so the money model must fit that.

### Four Actions (ERRC)
| Action | What we do |
|---|---|
| Eliminate | Energy timers and paywalls mid-story; combat and grinding; English-only text; internet requirement |
| Reduce | Session length (3-5 min); app size (must run on cheap Android); art cost (illustrated stills, little animation) |
| Raise | Writing quality; cultural authenticity (rituals, relatives, dialect); Hindi/Hinglish voice and text; replay value from the loop |
| Create | A "whodunit with your family" story format; share-and-guess moments on WhatsApp; a time-loop structure built from the three wedding days |

### Target non-customers (hypothesis)
People who do not call themselves gamers but watch short dramas and serials: women 18-35, small-town and non-English-first readers. Core players: mobile users 18-35 in India.

## 3. Story seed (draft, to be rewritten)
- Setting: a big family wedding over three days: Mehendi, Sangeet, Shaadi.
- You: a cousin of the bride, stuck reliving the same wedding.
- Hook: something goes wrong on the last day (the groom vanishes / a family heirloom disappears / a secret is exposed). Each loop resets at dawn on Day 1.
- Play: talk to relatives, collect gossip and clues, make choices that change how people treat you. Each loop unlocks new information and new dialogue.
- Tone: funny and warm, with real family drama underneath. Not horror.
- Ending: the truth, plus several endings depending on how you treated the family.

## 4. Product shape (v1 scope)
- Platform: Android first (India), iPhone later.
- Languages: Hinglish default; Hindi and English toggle.
- Works fully offline.
- Episodes: Episode 1 free (Day 1). Remaining episodes unlock once.
- Sessions: 3-5 minutes each; save anywhere.
- Notifications: one gentle daily "next episode / new loop" reminder.
- Payments: one-time unlock (price to be tested; see section 7). Android pays through Google Play Billing (UPI is available there in India). iPhone must use Apple in-app purchase. Check current store rules before building.
- Ads: optional rewarded ads for hints only. No forced ads.
- Accounts: required, but with no forms. The player signs in with the store account on their phone: "Sign in with Google" on Android and "Sign in with Apple" on iPhone. One tap after install, no password or signup.
  - The first sign-in needs internet once. After that the game works offline.
  - The account also holds cloud save, purchases and "restore purchase" on a new phone.
  - Note: the app stores do not log people in by themselves. The game has to use these sign-in services, which is simple to add.

## 5. Money model (changed from "subscription")
Free Episode 1, then a one-time "full story" unlock through UPI, plus optional rewarded ads for hints. A season pass for later seasons comes after we have players.
Why: subscriptions suit apps better than finite stories, and Indian users pay little through in-app purchases. Paid-upfront or one-time pricing has worked for small narrative games elsewhere (Reigns, Monument Valley), but those are hits; most small games earn little. This is a gamble, not a plan for guaranteed revenue.

## 6. Risks
- Hit-driven business: most games earn very little. Mitigation: test before building; keep scope tiny.
- Writing quality decides everything. Mitigation: write and test Episode 1 as text before any art or code.
- Wedding and family humor must be respectful across communities. Mitigation: avoid mocking any religion or caste; test with varied readers.
- Short-drama apps may capture the same audience. Mitigation: our edge is play and agency, not watching.
- Gap not yet confirmed in Play Store / App Store. Do a 5-minute store search (see section 8).
- Real-money gaming is banned in India. We do nothing like it.
- Required sign-in adds friction and can lose players at the first screen. Mitigation: one-tap store sign-in only, and add "would the sign-in put you off?" to the demand test.
- Privacy: we store only the minimum account data (an ID, save data and purchases). Write a privacy policy before launch; both stores require one.

## 7. Demand test (do this before Step 2)
Goal: find out if real people want this, with a clear pass/fail.

Who: 10 people, 18-35, in India. At least 5 should be non-gamers who watch short dramas or serials. Mix of genders, cities and small towns. Not close friends if possible.

How (10 minutes each, in person, call or voice note):
1. Past behavior first (do not pitch yet):
   - What do you do on your phone when you have 5 free minutes?
   - What was the last story (serial, short drama, game, book) you got hooked on? Why?
   - Have you ever paid for a game or story app? What and how much?
2. Read the 60-second pitch from `docs/episode1-outline.md` (section 1). If they want more, describe Scene 0 and Scene 8.
3. Ask:
   - Would you try this? When?
   - Which language would you want: Hindi, Hinglish or English?
   - What would make you stop playing?
   - If Episode 1 was free and the full story was a one-time payment, what price feels fair? (Do not suggest a number first; write down their answer. Then ask whether Rs 49, Rs 99 or Rs 199 feels too much.)
   - Who would you send it to?
   - The game asks you to sign in with your Google or Apple account on first launch. Does that bother you? Why?
4. Optional stronger test: ask them to leave a phone number or WhatsApp to be told at launch. Saying yes is weaker evidence than leaving contact details.

Scoring sheet (one row per person): gamer or not; would try this week (Y/N); language; fair price; would share (Y/N); left contact (Y/N); quote.

### Pass / fail rule
PASS if all are true across 10 people:
- At least 6 say they would try it this week.
- At least 4 name a fair price of Rs 49 or more.
- At least 5 say they would share it, or leave contact details.
- At least 3 of the 5 non-gamers are interested.

If it fails: change the concept (the story, the language or the format) once and retest. If it fails again, switch to the next candidate (Chai Stall mystery, or cross-border family caregiving).

## 8. Quick checks to do yourself
- Search the Google Play Store for: "Indian wedding mystery", "Hindi story game", "time loop story", "choice story Hindi". Note competitors and their ratings and install counts.
- Watch the top 5 videos listed in the research notes: ERRC explainer, Nintendo Blue Ocean example, Reigns GDC talk, Florence postmortem, India monetization short.

## 9. Step 1 is DONE when
- Demand test passes (section 7).
- Store check shows no direct competitor (section 8) or we adjust the concept.
- Scope and money model confirmed.

Then move to Step 2: design (story outline for Episode 1, screens, user flow, look and feel).
