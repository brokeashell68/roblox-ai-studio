# Cloud AI maintenance automation

The repository has two separate AI maintenance workflows. The active one uses Cloudflare Workers AI; the older OpenRouter workflow is optional and remains disabled unless separately configured.

## Active Cloudflare Workers AI workflow

Workflow: `.github/workflows/cloudflare-ai-maintenance.yml`

Worker: `roblox-ai-agent`

Model: `@cf/zai-org/glm-4.7-flash`

The workflow runs weekly, on manual dispatch, and after relevant pushes to `main`. It can run while the owner's PC is off because inference and validation run in cloud services.

### What it does

1. Sends an authenticated request to the Cloudflare Worker.
2. Provides an allowlisted snapshot of relevant public repository source.
3. Requests one small code improvement.
4. Validates and applies a proposed patch.
5. Restricts changes to one existing file under `game/src/`, with at most 80 changed lines.
6. Runs Python contract tests, actionlint, Luau compilation, and a Rojo build before opening a PR.
7. Opens a PR using GitHub Actions.
8. Dispatches a separate GitHub-native validation run for the exact proposal branch and commit.
9. Waits for that validation to pass, checks the PR head and unchanged `main` base, and confirms the exact one-file scope.
10. Automatically squash-merges only its own verified PR, then confirms GitHub reports `MERGED` with a merge commit.

The owner has authorized automatic merging for this bounded workflow. The workflow must not merge a stale proposal, a PR with an unexpected branch/base, a changed head, or a patch outside the allowed source scope.

### Required GitHub configuration

Repository variable:
- `CLOUDFLARE_AI_AGENT_ENABLED=true`

Repository secret:
- `CLOUDFLARE_WORKER_AUTH_TOKEN` — must match the Worker's `AGENT_AUTH_TOKEN`. Store it directly in GitHub Actions secrets; never paste it into chat or commit it.

GitHub Actions must be allowed to create pull requests. In **Settings → Actions → General → Workflow permissions**, enable **Allow GitHub Actions to create and approve pull requests**.

### Cost and data handling

The Worker uses Cloudflare Workers AI. The selected model has a free daily inference allowance subject to Cloudflare's current quota and rate limits; free usage is not unlimited or guaranteed. The Worker is authenticated and should receive only allowlisted public repository source. Never send API keys, secrets, cookies, private player data, or environment variables in model context.

The repository is public. Review the Worker and model provider's current data handling and quotas before changing models or expanding context. The workflow must remain within the $0 recurring budget; do not enable paid usage or silently fall back to a paid provider.

## Separate legacy OpenRouter workflow

Workflow: `.github/workflows/ai-maintenance.yml`

This is an independent, review-only alternative using `recursive/flint-v1.1:free` through OpenRouter. It is disabled unless both are configured:

- Repository variable `AI_AGENT_ENABLED=true`
- Repository secret `OPENROUTER_API_KEY`

It may propose changes to existing game source/docs files (up to three files and 240 changed lines), validates them, and opens a PR. It does not automatically merge or publish. It is not required for the active Cloudflare workflow. Do not enable it unless its separate third-party data handling and free-tier limits are acceptable.

## Deployment boundaries

- Every proposed change must pass CI before merging.
- Private staging publication and version-pinned Team Test are separate from AI code generation. They run only after a successful main-branch build and only when a dedicated private staging experience, its Universe ID and Place ID, and two least-privilege API keys are configured. Follow `docs/ROBLOX_STAGING_SETUP.md`.
- Production publishing is not enabled. No production place ID or production-scoped publishing credential is configured in this workflow.
- Do not enable public access, monetization, or production publishing as part of routine AI maintenance.
- If a model returns an invalid patch, a no-op, or a change outside the allowlist, fail safely without opening or merging a PR.
