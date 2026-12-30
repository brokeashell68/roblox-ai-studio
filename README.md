# Night Shift: Signal Desk

An AI-assisted Roblox experience project. GitHub is the source of truth; GitHub Actions builds the Roblox place from Luau source using Rojo.

## Current prototype

The first playable prototype now contains a short anomaly-inspection shift:

- Three inspectable facility rooms: Control Room, Security Office, and Entrance.
- Three visual anomalies represented by real changes to facility props.
- A server-owned round timer, anomaly selection, report validation, mistake limit, and score.
- A client reporting HUD that works with mouse, touch, and gamepad activation.
- Repeating rounds with an intermission and debrief.
- No paid gameplay advantages or monetization in the prototype.

This is an early prototype, not a finished or playtested release. The next required validation is to open the generated place in Roblox Studio and test the complete client/server loop, including mobile layout and multiple players.

## Repository layout

- `docs/GAME_DESIGN.md` — product and MVP design.
- `docs/OPPORTUNITY_RESEARCH.md` and `docs/OPPORTUNITY_REPORT.md` — concept research and caveats.
- `game/src/shared/` — shared configuration.
- `game/src/server/` — server-authoritative gameplay and facility generation.
- `game/src/client/` — client UI and input.
- `default.project.json` — Rojo mapping.
- `tests/` — Python repository and gameplay-contract checks.
- `.github/workflows/validate.yml` — cloud validation, Luau compilation, Rojo build, and artifact upload.

## Development loop

1. Make a focused change on a feature branch.
2. Run Python checks, Luau compilation, and Rojo build in GitHub Actions.
3. Review the generated `.rbxlx` artifact.
4. Playtest in Roblox Studio for physics, visuals, UI, replication, and multiplayer behavior.
5. Merge only after CI passes and the change is reviewed.

A push to `main` automatically triggers the GitHub Actions workflow. No separate Composio workflow dispatch is needed for normal development.

## Local testing

Open the downloaded `roblox-place` artifact from a successful Actions run in Roblox Studio. Studio playtesting is still required; a successful Rojo build does not prove the game works at runtime.

## Security and monetization

Never commit Roblox cookies, API keys, access tokens, or other secrets. Never automate fake visits, playtime, referrals, engagement, or purchases. No publishing or monetization automation is configured. Public releases and monetization changes remain approval-gated.

## Current status

The first-shift prototype is merged into `main`. GitHub Actions run #20 passed Python checks, Luau compilation, the Rojo build, and artifact upload. The prototype has not yet been runtime-tested in Roblox Studio or multiplayer. No Roblox experience has been published.
