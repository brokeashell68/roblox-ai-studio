# Opt-in cloud AI maintenance agent

The repository includes a disabled-by-default AI maintenance workflow. It can run while the owner's PC is off because it executes in GitHub Actions.

## What it does

When enabled, it runs once each week and after failed main-branch CI runs. It sends an allowlisted snapshot of this public repository and, when relevant, a sanitized CI log to the fixed model `recursive/flint-v1.1:free` through OpenRouter.

The agent may propose one small improvement. Its patch is restricted to:
- Existing files under `game/src/` and `docs/` only.
- At most three files and 240 changed lines.
- No file creation, deletion, or rename.

The OpenRouter agent cannot modify tests, scripts, workflows, dependencies, credentials, publishing, monetization, or repository permissions. It validates Python tests, Luau compilation, and a Rojo build before opening a proposal PR; it does not merge or publish. This is separate from the Cloudflare Workers AI workflow documented below.

The opt-in Cloudflare Workers AI workflow (`.github/workflows/cloudflare-ai-maintenance.yml`) is restricted to one existing `game/src/` file and at most 80 changed lines. It validates the proposal before opening a PR, dispatches a separate `workflow_dispatch` validation run for the exact proposal branch, waits for it to pass, verifies the exact PR head and unchanged `main` base, and then automatically squashes only that workflow's own PR. The resulting push to `main` runs the normal build. Private staging publishing and exact-version Team Test run only when the separate staging IDs and narrowly scoped Roblox API keys are configured. Production publishing is not enabled.

## Cost and limits

The selected model's input and output price is $0. OpenRouter free-model limits are 50 requests per day and 20 per minute for accounts that have not purchased credits. The workflow normally uses one request per weekly cycle or CI failure. Do not purchase credits; that would violate the $0 requirement. [Model and pricing](https://openrouter.ai/recursive/flint-v1.1%3Afree) · [Free-model rate limits](https://openrouter.ai/docs/api_reference/limits).

The model is designed for coding-agent tasks, but it is not a replacement for a stronger reasoning model or a Roblox Studio playtest. If it is unavailable or returns an invalid patch, the workflow fails safely and does not create a PR.

## Data handling

The repository is public. The agent sends only the allowlisted public source/docs and sanitized validation logs. It never includes GitHub secrets, Roblox API keys, cookies, or environment variables in the prompt.

OpenRouter's Recursive provider listing states that prompts sent with OpenRouter credentials are not used for training, but active public endpoints may retain prompts. This is **not zero-data-retention**. Do not enable the agent if you do not accept that provider retention. [Recursive provider data policy](https://openrouter.ai/provider/recursive).

## One-time opt-in

1. Create a free account at [OpenRouter](https://openrouter.ai/).
2. Create an API key. Do not purchase credits or enable paid model usage.
3. In the GitHub repository, open **Settings → Secrets and variables → Actions**.
4. Add the repository secret:
   - `OPENROUTER_API_KEY` — paste the key directly into the secret field. Never paste it into chat or commit it.
5. Add the repository variable:
   - `AI_AGENT_ENABLED` = `true`

The workflow remains disabled unless the variable is exactly `true`. It uses only the fixed `:free` model with provider fallbacks disabled. It cannot silently switch to a paid model.

## Review and controls

- Every change is an isolated branch and pull request.
- The agent never auto-merges.
- CI must pass before the PR is created, and a separate GitHub-native validation run is triggered.
- Review the diff before merging.
- To disable the agent, change `AI_AGENT_ENABLED` to `false` or remove the variable. No model requests will then be made.
