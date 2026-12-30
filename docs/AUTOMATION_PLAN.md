# Automation Architecture and Implementation Plan

Last reviewed: 2026-12-30

## Goal and constraints

Build a legitimate Roblox experience with the highest practical level of automation and a target recurring budget of $0. AI-assisted development is allowed. Public production publishing, monetization changes, purchases, and irreversible account actions require explicit owner approval. Never generate fake visits, playtime, referrals, engagement, or purchases.

A zero-cost setup cannot guarantee unlimited frontier-model inference or a permanently available cloud Roblox Studio instance. Automate cloud-friendly development and CI; reserve Studio-dependent testing for connected local sessions.

## Current architecture

1. **GitHub is the source of truth.** Code, design, tests, and release history are committed to the repository.
2. **GitHub's existing integration edits and inspects the repository.** Routine file commits are made through the GitHub connection. Do not use Composio for routine GitHub work when the GitHub connection already handles it.
3. **GitHub Actions triggers automatically on pushes to main and pull requests targeting main.** Normal development does not need a separate workflow_dispatch call.
4. **Rojo builds the place from source.** The CI workflow uses pinned Rojo 7.8.1 and uploads an .rbxlx artifact.
5. **Luau compilation is part of CI.** The workflow pins the official Luau 0.751 release and compiles every source file before the Rojo build. Run #20 verified this step.
6. **Private staging is cloud-published and server-tested.** After CI passes on `main`, the workflow can publish the exact `.rbxlx` artifact to a separate private staging experience using the Roblox Assets API, poll the publish operation, then start a version-pinned `TEAM_TEST` server through the experimental Game Server API. It runs Luau smoke checks and reads logs without Studio. It requires a staging-scoped `universe:publish` key and a separate `universe.place.luau-execution-session` read/write key. Use `TEAM_TEST`, never `TEAM_CREATE`, for CI checks. Production publishing remains separate and approval-gated.
7. **Roblox Studio MCP and Headless Studio are local.** Studio MCP supports reading/editing scripts, inspecting the data model, executing Luau, playtesting, input simulation, console inspection, and screenshots. Headless Studio is an early-access local process for Windows/macOS, still requiring the owner's signed-in computer and a connected MCP client. It is not a cloud Studio instance that runs while the PC is off.
8. **The active cloud AI maintenance agent uses Cloudflare Workers AI.** `.github/workflows/cloudflare-ai-maintenance.yml` calls the authenticated `roblox-ai-agent` Worker using `@cf/zai-org/glm-4.7-flash`. It runs weekly, manually, and on relevant pushes to `main` when `CLOUDFLARE_AI_AGENT_ENABLED=true`. It can modify only one existing `game/src/` file, up to 80 changed lines; it cannot change tests, workflows, dependencies, or monetization. The workflow validates the proposal, opens a PR, dispatches a separate GitHub-native validation run for the exact head commit, rechecks the unchanged `main` base and file scope, and automatically merges its own PR after checks pass. The user has authorized this bounded auto-merge. A post-merge verification bug was corrected and the main build passed after that correction. The separate OpenRouter workflow `.github/workflows/ai-maintenance.yml` remains disabled unless `AI_AGENT_ENABLED=true` and its own `OPENROUTER_API_KEY` is configured; it opens review PRs and does not merge. See `docs/AI_AGENT_SETUP.md`.
9. **Ropilot is not selected.** Its current BYO-AI free plan provides 500 Studio actions/month but requires a separate ChatGPT or Claude subscription; the AI-included plan is $20/month. New users may receive one-time starter credits, but that is not a recurring $0 plan. It requires its desktop app and Roblox Studio, so it does not meet the PC-off requirement. [Official pricing](https://ropilot.ai/pricing).
10. **Production Roblox Open Cloud publishing remains future work.** Private staging publishing is implemented but disabled until the user creates a separate private staging experience and configures two narrowly scoped keys. Production publishing must use a separate production-scoped key and an explicit approval gate.
11. **Production publishing stays approval-gated.** CI can build automatically. Uploading a production place, enabling monetization, and changing public experience settings require explicit owner approval.
12. **Analytics-driven improvements come after a real release.** Use legitimate Roblox analytics and player feedback. AI can prepare proposed updates; it must not fabricate engagement or deploy unreviewed monetization changes.

## What can run in the cloud

- Repository validation, Luau compilation, and Rojo builds on every push and pull request.
- Artifact upload for review and later approved publishing.
- Scheduled repository health reports and release notes.
- AI-assisted code changes through a vetted browser/cloud agent, if its privacy and repository permissions are acceptable.
- Automatic publish to the separate private staging place and version-pinned Team Test smoke checks once configured.
- Approved Open Cloud publishing after credentials and target experience are configured.

## What still needs Studio or human oversight

- Visual inspection of generated 3D environments and UI.
- Real client-side, touch, gamepad, camera, and multiplayer UI testing (the current Team Test task runner executes server scripts only).
- Runtime verification of physics, replication, UI, camera, mobile controls, and real player experience.
- Multiplayer playtesting with multiple clients.
- Reviewing AI-generated assets and scripts for quality, security, originality, and performance.
- Final approval of live releases and monetization.

Roblox Studio MCP now includes playtest automation and virtual input support. That can make local Studio testing much more automated once a compatible client is connected. It still depends on an active Studio session.

## Implementation phases

### Phase 0 — CI foundation

- [x] GitHub repository and source layout.
- [x] Enable weekly Dependabot updates for GitHub Actions dependencies.
- [x] Add a weekly scheduled CI health check (staging deployment is excluded from scheduled runs).
- [x] Add a pull-request review checklist template.
- [x] Add a Cloudflare Workers AI maintenance agent with bounded patches, independent validation, and verified automatic PR merging.
- [ ] Optionally enable the separate legacy OpenRouter review-only agent; this is not required for the active Cloudflare workflow.
- [x] Correct Python test discovery.
- [x] Pin Rojo and build an .rbxlx artifact.
- [x] Upload the build artifact from GitHub Actions.
- [x] Verify pinned Luau compiler installation and source compilation in Actions run #20.
- [ ] Add formatting and static analysis only after validating compatibility with Roblox engine globals and project conventions.

### Phase 1 — First playable slice

- [x] Add a server-generated three-room facility.
- [x] Add three data-driven visual anomaly variants.
- [x] Add server-owned timed rounds, answer validation, report cooldowns, mistake limits, score, and repeat cycles.
- [x] Add a client reporting HUD and map it through Rojo.
- [ ] Verify runtime behavior in Roblox Studio or a private Team Test server.
- [x] Add a private staging publisher that polls the Roblox Assets API operation and exports the exact place version.
- [x] Add a version-pinned Team Test server smoke-test runner and a server-side Luau smoke script.
- [ ] Create a private staging experience and two least-privilege Open Cloud keys; configure repository secrets and variables.
- [ ] Verify automatic staging publish and Team Test against a real Roblox place.
- [ ] Test solo, multiple clients, mobile layout, player joining mid-round, and server/client failure paths.
- [ ] Improve the art, audio, lighting, camera, and onboarding after the core loop is proven.

### Phase 2 — AI development and Studio bridge

- [x] Compare Ropilot, CodeLazr, and GitHub Copilot. Ropilot fails the PC-off and recurring $0 inference constraints. CodeLazr offers a $0 browser agent using free models, reads/edits GitHub repositories, stages diffs, and can use CI errors for bounded retries; it has no shell or execution sandbox, tasks have time limits, and timeout can commit changes. It is not a persistent scheduled agent. Do not connect it until repository OAuth scope and third-party model data handling are acceptable. [CodeLazr limits](https://www.codelazr.com/limits) · [CodeLazr terms](https://www.codelazr.com/terms). GitHub Copilot Free includes limited AI credits, but Copilot cloud-agent access is not a dependable unlimited automation backend. [Copilot plans](https://docs.github.com/en/copilot/get-started/plans).
- [ ] Keep the existing GitHub integration as the primary code-edit path; evaluate CodeLazr only if the user explicitly authorizes its GitHub OAuth app and third-party model processing.
- [x] Implement a tightly constrained GitHub Actions AI cycle using the Cloudflare Workers AI Worker; keep the OpenRouter alternative separate and opt-in.
- [ ] Connect a trusted MCP client to Roblox Studio.
- [ ] Verify Studio read/edit/execute/playtest/log/screenshot capabilities in this project.
- [ ] Keep Git as source of truth and reconcile Studio edits back into commits.
- [x] Investigate Roblox Headless Studio early access and the newer Open Cloud Game Server API. The former still runs on the local PC; the latter is the preferred cloud runtime path for server smoke tests.
- [ ] Connect a trusted MCP client to Roblox Studio only if local visual/client testing is needed.

### Phase 3 — Safe deployment

- [ ] Create the private staging experience and configure its staging-only publish and Team Test keys (see `docs/ROBLOX_STAGING_SETUP.md`).
- [ ] Verify the private staging publish-and-test pipeline.
- [ ] Create a separate production experience and production-scoped Open Cloud key only after the game is ready.
- [ ] Add a separate protected production deployment workflow with an explicit approval gate and operation polling.
- [ ] Test against the private staging experience before any public release.
- [ ] Verify the exact uploaded version and target place.

### Phase 4 — Operate and improve

- [ ] Collect legitimate analytics and qualitative feedback.
- [ ] Generate scheduled reports on onboarding, round completion, retention, crashes, and performance.
- [ ] Have AI prepare ranked improvements in feature branches.
- [ ] Require CI and Studio playtesting before release.
- [ ] Review current Creator Rewards and monetization rules before enabling any monetization.

## Verified project status (2026-12-30)

- Main branch includes the first-shift prototype, private staging publisher and version-pinned Team Test runner, staging setup guide, disabled-by-default AI maintenance workflow, AI setup guide, weekly Dependabot configuration, scheduled CI health check, and pull-request template.
- Main branch Actions run #20 passed Python gameplay-contract checks, Luau 0.751 compilation, Rojo 7.8.1 installation, place build, and artifact upload.
- The first-shift implementation from PR #2 has been merged into `main`.
- It includes server facility generation, anomaly variants, a server-authoritative round loop, a client reporting HUD, expanded Python checks, and pinned Luau compilation in CI.
- Actions run #19 passed the first-shift PR build; run #20 passed on `main` after merge.
- PR #3 added the optional Roblox Game Server API Team Test smoke runner and Luau smoke script. Its PR run #24 passed Python syntax checks, gameplay-contract tests, Luau compilation, Rojo build, and artifact upload; the PR was merged to `main`.
- Main-branch Actions run #59 passed Python automation compilation, 17 Python contract/safety tests, actionlint across all workflows, Luau compilation, Rojo 7.8.1 build, and artifact upload (5,754 bytes). The private staging publish-and-test job was skipped because staging IDs and keys are not configured.
- Dependabot created and passed PRs updating checkout, setup-python, and upload-artifact; all three were merged. The artifact download action was independently updated to v8.0.2.
- Weekly CI health checks are scheduled; scheduled runs validate and build only, and never publish to staging.
- The AI maintenance workflow is merged but disabled by default. Its first workflow_run was correctly skipped because `AI_AGENT_ENABLED` is not set. No OpenRouter key is stored and no third-party model request has been made by CI.
- No Roblox experience or Roblox API keys have been configured yet. No real Roblox server runtime test has run. Studio MCP was enabled previously, but no client connection or Studio playtest has been verified.
- Studio runtime and multiplayer behavior have not yet been verified.
- No Roblox experience is connected to Open Cloud.
- No automated publishing is configured.
- No game has been published.

## Acceptance criteria

- A clean push builds a Roblox place artifact and passes Python and Luau checks.
- The generated place opens in Studio and the first shift works in a real playtest.
- Solo and multiplayer flows are tested; client input cannot determine the server's answer or award arbitrary score.
- Studio-dependent checks and limitations are reported honestly.
- A manually approved deployment uploads the exact reviewed artifact to the intended Roblox place and verifies completion.
- Secrets are scoped and never exposed to build logs or untrusted pull-request workflows.
- The recurring workflow stays within the $0 budget or clearly flags any cost.


## Automation verification update (2026-12-31)

- GitHub Actions was permitted to create pull requests after the repository setting **Allow GitHub Actions to create and approve pull requests** was enabled.
- Cloudflare agent run #52835247328 generated proposal branch `cloudflare-ai/proposal-52835247328` and opened PR #45.
- The exact proposal's independent `workflow_dispatch` validation run #52835298493 passed. The proposal changed only `game/src/client/RoundClient.client.lua` and added a specific player-facing message for the `CharacterUnavailable` response.
- The automation merged PR #45 as commit `0949c8636dee7520ed55f2d7808d1e73ef60d964`. Its final verification incorrectly expected the GitHub CLI state `CLOSED` rather than `MERGED`, so the workflow run was marked failed after the merge had actually succeeded.
- PR #46 corrected the post-merge state check to require `MERGED`, a merge timestamp, and a merge commit SHA. Its pull-request validation passed, it was merged as `1b4dfeb9e59b54f19b5e0dc6c33a10c09375c67b`, and the subsequent main-branch validation/build run #52835789650 passed.
- The private staging job remains skipped because the separate staging experience IDs and two least-privilege Roblox API keys have not been configured. No Roblox place has been published by this pipeline yet.
- Production publishing remains disabled. The automatic merge authorization applies only to the bounded Cloudflare AI proposal workflow; it does not authorize publishing to a public production experience.
