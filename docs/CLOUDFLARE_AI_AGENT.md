# Cloudflare AI maintenance agent

This opt-in agent uses the authenticated `roblox-ai-agent` Cloudflare Worker and
`@cf/zai-org/glm-4.7-flash`. It runs in GitHub Actions, so the owner's PC can be off.

## What it does

When enabled, it runs weekly or when manually started. It sends an allowlisted snapshot of
selected public repository files to the Worker. The model may propose one small improvement.
The local script validates the patch before it can be committed:

- Existing files under `game/src/` and `docs/` only.
- At most three files and 240 changed lines.
- No file creation, deletion, rename, binary patch, tests, scripts, workflows, dependencies,
  credentials, publishing, or monetization changes.
- Python contract tests, actionlint, Luau compilation, and a pinned Rojo build must pass.
- A pull request is opened for owner review. The agent never merges or publishes.

The older OpenRouter-based `ai-maintenance.yml` remains separate and disabled.

## Data sent to Cloudflare

The agent sends these selected files as model context:

- `README.md`
- `docs/GAME_DESIGN.md`
- `docs/AUTOMATION_PLAN.md`
- `game/src/shared/GameConfig.lua`
- `game/src/server/Services/AnomalyCatalog.lua`
- `game/src/server/Services/FacilityBuilder.lua`
- `game/src/server/Services/RoundService.lua`
- `game/src/client/RoundClient.client.lua`

These files are already in this public GitHub repository. The request excludes GitHub Actions
secrets, Roblox credentials, cookies, environment variables, and CI logs. The Worker token is
sent only in the HTTPS Authorization header and is not included in the model prompt.
Cloudflare processes the selected source and documentation to generate its response. The model
is listed with zero data retention, but that does not guarantee every Cloudflare operational
system retains no metadata.

## Free usage

The Worker uses Cloudflare Workers AI. Its current free allowance is 10,000 Neurons per day,
subject to Cloudflare's limits and availability. This agent makes one inference request per
scheduled or manually started cycle. If the allowance is exhausted, the request can fail.
The workflow does not upgrade the account, enable paid usage, or fall back to another provider.

## One-time opt-in

In the repository, open **Settings → Secrets and variables → Actions**:

1. Under **Variables**, add `CLOUDFLARE_AI_AGENT_ENABLED` with value `true`.
2. Confirm the existing repository secret `CLOUDFLARE_WORKER_AUTH_TOKEN` is present.
   Never paste the token into chat, source files, or workflow logs.

The workflow is disabled unless the variable is exactly `true`. Change it to `false` or
delete it to stop future model requests. Manual runs are subject to the same gate.

## Review and controls

- Every proposal is created on a separate branch and opened as a pull request.
- The agent never auto-merges, publishes, creates a Roblox experience, or changes monetization.
- A successful build is not a substitute for Roblox Studio playtesting.
- Review every diff before merging.
