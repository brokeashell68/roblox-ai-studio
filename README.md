# Night Shift: Signal Desk

An AI-assisted Roblox experience project. GitHub is the source of truth; GitHub Actions builds the Roblox place from Luau source using Rojo.

## Current prototype

The first playable prototype now contains a short anomaly-inspection shift:

- Three inspectable facility rooms: Control Room, Security Office, and Entrance.
- Ten anomaly variants, with two distinct-room anomalies per shift and server-validated reports.
- A server-owned round timer, anomaly selection, report validation, mistake limit, and score.
- A client reporting HUD that works with mouse, touch, and gamepad activation.
- Repeating rounds with an intermission and debrief.
- No paid gameplay advantages or monetization in the prototype.

This is an early prototype, not a finished or playtested release. The next required validation is to open the generated place in Roblox Studio and test the complete client/server loop, including mobile layout and multiple players.

## Repository layout

- `docs/GAME_DESIGN.md` — product and MVP design.
- `docs/ROBLOX_STAGING_SETUP.md` — one-time private staging setup for automatic cloud publishing and Team Test smoke checks.
- `docs/AI_AGENT_SETUP.md` — opt-in free cloud AI maintenance agent and data-handling details.
- `docs/OPPORTUNITY_RESEARCH.md` and `docs/OPPORTUNITY_REPORT.md` — concept research and caveats.
- `game/src/shared/` — shared configuration.
- `game/src/server/` — server-authoritative gameplay and facility generation.
- `game/src/client/` — client UI and input.
- `default.project.json` — Rojo mapping.
- `tests/` — Python repository and gameplay-contract checks.
- `.github/workflows/validate.yml` — cloud validation, Luau compilation, Rojo build, artifact upload, and optional private staging Team Test.
- `.github/dependabot.yml` — weekly GitHub Actions dependency updates.
- `.github/pull_request_template.md` — standard review and safety checklist.

## Development loop

1. Make a focused change on a feature branch.
2. Run Python checks, Luau compilation, and Rojo build in GitHub Actions.
3. Review the generated `.rbxlx` artifact.
4. Playtest in Roblox Studio for physics, visuals, UI, replication, and multiplayer behavior.
5. Merge only after CI passes. The opt-in Cloudflare AI proposal workflow can automatically merge its own single-file proposal only after its PR checks pass and the base branch is confirmed unchanged.

A push to `main` automatically triggers the GitHub Actions workflow. No separate Composio workflow dispatch is needed for normal development.

## Local testing

Open the downloaded `roblox-place` artifact from a successful Actions run in Roblox Studio. Studio playtesting is still required; a successful Rojo build does not prove the game works at runtime.

## Security and monetization

Never commit Roblox cookies, API keys, access tokens, or other secrets. Never automate fake visits, playtime, referrals, engagement, or purchases. Private staging publishing is supported and runs only when its dedicated staging IDs and scoped Open Cloud keys are configured. Production publishing and monetization remain disabled and approval-gated.

## Current status

The first-shift prototype, private staging CI/CD, and two separate AI maintenance workflows are merged into `main`. The OpenRouter-based agent is disabled unless its free API key and `AI_AGENT_ENABLED` variable are configured; it only opens review PRs. The Cloudflare Workers AI agent is enabled separately with `CLOUDFLARE_AI_AGENT_ENABLED` and its Worker token; it may automatically merge its own single-file proposal only after independent validation and exact-branch checks. Private staging publication and Team Test remain conditional on the separate staging IDs and two narrowly scoped Open Cloud keys; their configuration is not currently confirmed. Production publishing remains disabled.
