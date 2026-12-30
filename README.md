# Roblox AI Studio

An AI-assisted Roblox game research and development project.

## Goals

- Find a game opportunity using evidence about player demand, competition, retention, and feasible scope.
- Build a genuine game that offers real player value.
- Keep gameplay and progression server-authoritative where practical.
- Validate changes automatically with GitHub Actions.
- Require owner approval before choosing the final concept, publishing, or changing monetization.

## Repository layout

- `docs/OPPORTUNITY_RESEARCH.md` — research rubric and decision process.
- `game/src/shared/` — shared Luau configuration and modules.
- `game/src/server/` — server-side Luau code.
- `default.project.json` — Rojo project mapping.
- `tests/` — lightweight repository validation.
- `.github/workflows/` — automated checks.

## Development workflow

1. Research and compare multiple game concepts.
2. Present evidence, trade-offs, and a recommended MVP for approval.
3. Implement the approved concept in small, reviewable changes.
4. Run automated checks and test gameplay in Roblox Studio.
5. Obtain explicit approval before publishing or enabling monetization.

## Local tooling

The source tree is mapped with [Rojo](https://rojo.space/). Open the project in Roblox Studio and use a compatible Rojo workflow to sync the source tree.

## Security

Never commit Roblox cookies, API keys, access tokens, or other secrets. Use repository secrets only when a later workflow genuinely requires them. Do not automate fake visits, playtime, engagement, or other platform manipulation.

## Current status

The provisional concept is **Night Shift: Signal Desk**. The repository contains its design and an initial server-side scaffold, but it is not yet a complete playable game. The current GitHub Actions workflow runs lightweight Python scaffold checks only; it does not yet build or playtest a Roblox place. No experience has been published and no automated publishing is configured. See `docs/AUTOMATION_PLAN.md` for the implementation roadmap.
