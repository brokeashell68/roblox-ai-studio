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
6. **Roblox Studio MCP is local.** It is built into Studio and supports reading/editing scripts, inspecting the data model, executing Luau, playtesting, input simulation, console inspection, and screenshots. It requires Studio and a connected MCP client on the owner's computer; it is not a cloud Studio instance that runs with the PC off.
7. **Ropilot is not selected.** Its current free tier provides 500 Studio actions/month but requires a separate ChatGPT or Claude subscription for BYO inference; the AI-included plan costs $20/month. It also requires its desktop app and Roblox Studio, so it does not meet the PC-off cloud-first requirement. Revisit only if those constraints change.
8. **Roblox Open Cloud is the future deployment path.** A narrowly scoped user-owned key may be stored as a GitHub Actions secret after the experience exists. Do not create or expose a key until publishing is being implemented.
9. **Production publishing stays approval-gated.** CI can build automatically. Uploading a production place, enabling monetization, and changing public experience settings require explicit owner approval.
10. **Analytics-driven improvements come after a real release.** Use legitimate Roblox analytics and player feedback. AI can prepare proposed updates; it must not fabricate engagement or deploy unreviewed monetization changes.

## What can run in the cloud

- Repository validation, Luau compilation, and Rojo builds on every push and pull request.
- Artifact upload for review and later approved publishing.
- Scheduled repository health reports and release notes.
- AI-assisted code changes through a vetted browser/cloud agent, if its privacy and repository permissions are acceptable.
- Approved Open Cloud publishing after credentials and target experience are configured.

## What still needs Studio or human oversight

- Visual inspection of generated 3D environments and UI.
- Runtime verification of physics, replication, UI, camera, mobile controls, and real player experience.
- Multiplayer playtesting with multiple clients.
- Reviewing AI-generated assets and scripts for quality, security, originality, and performance.
- Final approval of live releases and monetization.

Roblox Studio MCP now includes playtest automation and virtual input support. That can make local Studio testing much more automated once a compatible client is connected. It still depends on an active Studio session.

## Implementation phases

### Phase 0 — CI foundation

- [x] GitHub repository and source layout.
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
- [ ] Verify runtime behavior in Roblox Studio.
- [ ] Test solo, multiple clients, mobile layout, player joining mid-round, and server/client failure paths.
- [ ] Improve the art, audio, lighting, camera, and onboarding after the core loop is proven.

### Phase 2 — AI development and Studio bridge

- [x] Compare Ropilot and CodeLazr at a product-capability level. Ropilot fails the PC-off and free-inference constraints. CodeLazr offers browser-based GitHub edits with free models but has no shell or execution sandbox; it depends on CI for tests and does not provide continuous autonomous operation. Do not grant it repository access until its data handling is independently satisfactory.
- [ ] Keep the existing GitHub integration as the primary code-edit path; only add a third-party agent if it demonstrably reduces manual work enough to justify its repository access.
- [ ] Connect a trusted MCP client to Roblox Studio.
- [ ] Verify Studio read/edit/execute/playtest/log/screenshot capabilities in this project.
- [ ] Keep Git as source of truth and reconcile Studio edits back into commits.
- [ ] Investigate Roblox headless Studio availability and limitations; do not assume account access.

### Phase 3 — Safe deployment

- [ ] Create a Roblox experience and record Universe ID and Place ID.
- [ ] Create a user-owned Open Cloud key restricted to that experience and the minimum publishing scope.
- [ ] Store it only as a GitHub Actions secret.
- [ ] Add a separate protected deployment workflow with an explicit approval gate and operation polling.
- [ ] Test against a private test experience before any public release.
- [ ] Verify the exact uploaded version and target place.

### Phase 4 — Operate and improve

- [ ] Collect legitimate analytics and qualitative feedback.
- [ ] Generate scheduled reports on onboarding, round completion, retention, crashes, and performance.
- [ ] Have AI prepare ranked improvements in feature branches.
- [ ] Require CI and Studio playtesting before release.
- [ ] Review current Creator Rewards and monetization rules before enabling any monetization.

## Verified project status (2026-12-30)

- Main branch commit: `611c6193f5c3706450228b3a4f2400ef44f399e9`.
- Main branch Actions run #20 passed Python gameplay-contract checks, Luau 0.751 compilation, Rojo 7.8.1 installation, place build, and artifact upload.
- The first-shift implementation from PR #2 has been merged into `main`.
- It includes server facility generation, anomaly variants, a server-authoritative round loop, a client reporting HUD, expanded Python checks, and pinned Luau compilation in CI.
- Actions run #19 passed the PR build; run #20 passed again on `main` after merge.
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
