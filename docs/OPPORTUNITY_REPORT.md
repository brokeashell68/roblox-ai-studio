# Roblox opportunity research — 30 December 2026

## Executive recommendation

**Provisional recommendation: a cooperative anomaly-investigation game with a job-simulation wrapper.** Working title: **Night Shift: Signal Desk**.

Players work as a small overnight inspection team at a remote facility. Each round, they inspect rooms and camera feeds, compare observations against a changing rulebook, and report anomalies before a threat meter fills. Different players can receive different information (field inspector, camera operator, dispatcher), so communication matters. It should remain playable solo with the other roles handled by simple in-game systems.

This is a direction to prototype, not a claim that success or Robux earnings are likely. The market evidence supports interest in horror, simulation, and anomaly-based play, but does not prove demand for this exact hybrid. Validate the first 5–10 minutes with real players before expanding it.

## What the market evidence says

- Roblox's 2026 Replay says horror was the seventh-most-searched query and searches rose 24% year over year. Roblox also reported that 90% of players try at least one new game each month, suggesting discovery is open to new experiences, though not guaranteed.
- Third-party December 2026 chart trackers show simulation as the largest broad genre by concurrent players. One tracker estimated about 3.25 million concurrent players across 132 simulation-chart games on 30 December; it also estimated only 1 in 18 recently created simulation games reached 1,000 visits after a week. Treat these as directional tracker data, not official Roblox analytics.
- A December 2026 chart snapshot lists established experiences such as Blox Fruits, Steal An Egg, Brookhaven, 99 Nights in the Forest, and Bee Swarm Simulator among the largest games. Competing head-on with their scale and content volume is not realistic for a small new project.
- Roblox's own developer guidance says low retention should be addressed by improving the first session and core loop, adding meaningful reasons to return, and iterating from player feedback—not by trying to monetize a weak experience.

## Candidate comparison

Scores are qualitative (1 = weak, 5 = strong) for a small AI-assisted team. Competition score is higher when the niche appears less crowded or easier to differentiate.

| Candidate | Demand signal | Differentiation room | MVP feasibility | Replayability | Overall |
|---|---:|---:|---:|---:|---:|
| Co-op anomaly investigation / night-shift sim | 4 | 3 | 4 | 4 | 15/20 |
| General incremental/collection simulator | 5 | 1 | 4 | 3 | 13/20 |
| Large co-op survival horror adventure | 4 | 2 | 2 | 4 | 12/20 |

### 1. Co-op anomaly investigation / night-shift sim — recommended

**Why it made the shortlist:** horror search interest is growing, and a job-simulation loop can make the premise immediately understandable. A small set of modular rooms, camera feeds, rule checks, and randomized anomaly definitions is feasible for an MVP. Role-based information gives friends a reason to talk instead of merely running through the same map.

**Competition and warning:** anomaly-spotting and night-shift horror already exist. Scary Shawarma Kiosk: the ANOMALY demonstrates strong demand for the “ordinary job becomes unsettling” premise, while Find The Anomaly is a direct comparison for anomaly hunting. We must not copy their setting, rules, assets, maps, or exact gameplay. The differentiator should be cooperative information asymmetry and a procedural inspection workflow, not simply more jump scares.

**MVP:** one compact facility; 3 player roles; 10–15 authored anomaly types; 5–7 minute rounds; solo fallback; clear tutorial delivered through play; no paid advantages. Test with 2–4 players and measure whether they understand the objective, finish a round, and voluntarily start another.

### 2. General incremental / collection simulator

**Why it is attractive:** simulation has the largest broad player pool in current chart snapshots, and successful games show that collection and progression can support repeat play.

**Why it loses:** the category is crowded with established simulators and tycoons. A generic “collect, sell, upgrade, unlock zones” loop offers no clear reason to choose ours. Public developer discussions repeatedly identify weak differentiation and repetitive automation/paywall pacing as problems. We should not enter this category without a genuinely distinctive interaction.

### 3. Large co-op survival horror adventure

**Why it is attractive:** 99 Nights in the Forest and other co-op horror games demonstrate strong demand for group survival experiences.

**Why it loses:** building enough environments, enemy behaviors, progression, sound, and content to compete is a much larger production burden. It also risks empty-server problems if the core loop requires a large group. A compact session-based game is a better first project.

## Proposed core loop

1. **Briefing:** players receive a short shift briefing and the current inspection rules.
2. **Inspect:** field players visit a small number of rooms while the camera operator checks feeds.
3. **Compare:** players identify mismatches, missing objects, unusual behavior, or rule violations.
4. **Report:** the dispatcher submits a report with a location and anomaly category.
5. **Resolve:** correct reports earn shift score; mistakes raise the threat level.
6. **Debrief:** unlock cosmetic equipment, new room variants, and harder rule sets through earned progression.

The loop must be fun without purchases. Monetization, if the game earns a real audience, should be limited to optional cosmetics, emotes, and private-server convenience. No paid power, fake engagement, artificial playtime, or manipulative purchase prompts.

## Validation gates before full production

- Build only the first playable round.
- Test with at least 10–20 people across mobile and desktop; include solo and friend groups.
- Record tutorial completion, round completion, first-round duration, voluntary second-round starts, and qualitative confusion points.
- Do not scale content until players can explain the goal without help and a meaningful share voluntarily replay.
- Use Creator Analytics after release; do not infer retention from raw visits or one playtest.

## Monetization reality check

Roblox Creator Rewards currently documents a Daily Engagement Reward of 5 Robux for a qualifying Active Spender who plays an experience for at least 10 minutes, provided it is among that user's first three experiences launched that day. Active Spender status requires at least US$9.99 spent on Roblox in the prior 60 days. Additional terms and restrictions apply. This is not a payment for every player and should not be treated as predictable income.

Audience Expansion Rewards have separate requirements, including ID verification and good standing, and are based on qualifying new/returning users and purchases. Check the live Creator Hub eligibility panel before relying on this stream.

## Evidence and sources

1. Roblox, **The 2026 Roblox Replay: What Players Searched, Wore, and Watched, and What Comes Next** (15 Dec 2026): https://about.roblox.com/newsroom/2026/12/the-2026-roblox-replay-what-players-searched-wore-and-watched-and-what-comes-next
2. Roblox Creator Hub, **How do I make money?**: https://create.roblox.com/docs/get-started/monetization
3. Roblox Creator Hub, **Creator Rewards**: https://create.roblox.com/docs/creator-rewards
4. Roblox Developer Forum, **Boost Your Discovery by Building Games People Want to Play** (2026): https://devforum.roblox.com/t/boost-your-discovery-by-building-games-people-want-to-play/4779042
5. Roblox Developer Forum, **DISASTERY — low retention and monetization, looking for feedback** (2026): https://devforum.roblox.com/t/disastery-low-retention-and-monetization-looking-for-feedback/4571826
6. PlaySurge, **Top 100 Roblox Games of December 2026** (third-party tracker): https://playsurge.gg/reports/roblox-december-2026
7. Akbas Radar, **Roblox games by genre** (third-party chart tracker; 30 Dec 2026): https://radar.akbas.app/genres
8. Rolimon's, **Scary Shawarma Kiosk: the ANOMALY** (third-party game stats): https://www.rolimons.com/game/137826330724902
9. Roblox Horror, **Co-op charts** (third-party chart tracker): https://robloxhorror.com/category/co-op

## Confidence and limitations

- **Moderate confidence** that horror + anomaly investigation has a live audience.
- **Low-to-moderate confidence** that this specific cooperative role-based twist is underserved; it needs competitor playtesting and direct player feedback.
- Third-party charts are snapshots and use different collection methods. Their numbers should not be treated as Roblox internal analytics.
- The recommendation is based on market signals and production scope, not a revenue forecast. No income, ranking, or discovery outcome is guaranteed.
