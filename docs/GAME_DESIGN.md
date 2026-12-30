# Night Shift: Signal Desk — initial game design

## Product direction

A short-session cooperative anomaly-investigation game wrapped in a night-shift inspection job. Players are a team monitoring a remote facility. The facility appears normal, but each shift contains a small set of anomalies that must be detected and reported.

This is the selected initial prototype direction based on the opportunity research in [OPPORTUNITY_REPORT.md](OPPORTUNITY_REPORT.md). It is not a promise of popularity or earnings.

## Target experience

- 1–4 players per server; solo mode must remain playable.
- A round should take approximately 5–7 minutes.
- Mobile-first interaction: large readable controls, no precision mouse-only actions.
- Tension from observation, uncertainty, and coordination; not constant jump scares.
- Every round should be understandable without reading a long tutorial.

## Core loop

1. Briefing shows the shift rules and objective.
2. Players inspect rooms and camera feeds.
3. Players compare observations with the normal facility state.
4. Players report an anomaly with its room and category.
5. Correct reports award score; incorrect reports consume limited team mistakes.
6. The shift ends with a debrief and earned progression.

## Roles

- **Field Inspector:** explores rooms and checks physical details.
- **Camera Operator:** inspects camera feeds and spots remote anomalies.
- **Dispatcher:** tracks reports, rules, and team status.

For solo play, the player can switch between stations or receive enough information to complete the round alone. Do not make matchmaking or voice chat mandatory.

## MVP scope

- One compact facility with 3 inspectable rooms.
- One short onboarding shift.
- 10–15 anomaly definitions using data, not bespoke scripts for each anomaly.
- Three anomaly categories: visual change, object/state change, and suspicious visitor behavior.
- A server-authoritative round state and report validation.
- Basic UI for briefing, inspection, reporting, timer, and debrief.
- One earned cosmetic reward track; no paid gameplay advantages.

## Explicitly out of scope for MVP

- Large open world.
- Procedural room generation.
- Trading, pets, loot boxes, or complex inventory.
- Paid boosts or pay-to-win products.
- Voice-chat dependency.
- Automatic publishing or monetization activation.

## Technical rules

- The server owns round state, anomaly selection, timers, scoring, and report validation.
- The client may request an action but cannot tell the server that a report is correct.
- Validate every remote payload, rate-limit reports, and never trust client-supplied score or currency.
- Keep anomaly definitions data-driven so content can be added without duplicating round logic.
- Save only the minimum persistent player data needed for MVP; test data-store failures and retries.

## Playtest gates

Before adding more rooms or progression, test with 10–20 people on desktop and mobile.

Track:
- time to first meaningful action;
- onboarding completion;
- round completion;
- correct and incorrect report rates;
- percentage of players who voluntarily start another round;
- whether teams communicate and understand the roles;
- qualitative reports of confusion, boredom, or unfairness.

If players do not understand the task or voluntarily replay the first shift, fix the core loop before adding monetization or more content.

## Monetization principles

Any later monetization must be optional and cosmetic or convenience-focused. The base experience must be complete and enjoyable without purchases. Never simulate visits, playtime, engagement, or purchases.
