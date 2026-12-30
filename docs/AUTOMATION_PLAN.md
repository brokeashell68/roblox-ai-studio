# Automation Architecture and Implementation Plan

Last reviewed: 2026-12-30

## Goal and constraints

Build and operate a legitimate Roblox experience with the highest practical level of automation, a one-time setup effort, and a target recurring budget of $0. AI-assisted development is allowed, but publishing, monetization changes, purchases, and irreversible account actions require the owner's explicit approval. Never generate fake visits, playtime, referrals, or engagement.

A zero-cost setup cannot guarantee unlimited frontier-model inference or a permanently available cloud Roblox Studio instance. The design therefore automates cloud-friendly work and reserves Studio-dependent work for an occasional local session.

## Selected architecture

1. **GitHub repository is the source of truth.** All code, design decisions, tests, and release history live in version control.
2. **Rojo builds the place from source.** Keep scripts and shared configuration in text files. Add a deterministic build step that produces an .rbxlx or .rbxl artifact.
3. **GitHub Actions performs cloud CI.** On every push and pull request: install pinned tool versions, build the place, run Luau formatting/lint/type checks where practical, run Python repository tests, and upload the built place as an artifact. Public-repository hosted Actions are the intended no-monthly-fee CI option, subject to GitHub's current usage policies and limits.
4. **Roblox Studio MCP is the preferred Studio bridge.** It can inspect/edit the live Studio data model, execute Luau, playtest, inspect logs/screenshots, and simulate player input. It normally requires Studio and an MCP client running on the owner's PC.
5. **Ropilot is optional, not foundational.** Its current free Actions tier is limited to 500 Studio actions/month and requires the user's own ChatGPT or Claude subscription for inference. Paid plans are outside the $0 target. Use it only if its free allowance is useful and the privacy trade-off is acceptable.
6. **Roblox Open Cloud is the deployment interface.** After a place exists on Roblox, a narrowly scoped user-owned API key can allow GitHub Actions to upload a built place. Store the key only as a GitHub Actions secret. Scope it to the specific experience and the minimum required operation.
7. **Publishing is gated.** CI can build and test automatically. Production publishing must be a separate manually dispatched workflow or protected deployment step that requires explicit owner approval. Never put the publish key in source files or expose it to untrusted pull-request workflows.
8. **Analytics-driven updates.** Once live, review legitimate Roblox analytics and player feedback. An AI agent can prepare proposed changes and reports; it must not fabricate engagement or deploy unreviewed monetization changes.

## What can be fully automated

- Repository checks and build artifacts on every commit.
- Dependency/tool version pinning and reproducible builds.
- Static analysis, formatting checks, and unit tests that do not require Roblox Studio.
- Scheduled repository health checks and release reminders.
- Uploading a prebuilt place to Roblox after an owner-approved deployment.
- Generating a change summary and release notes from committed changes.

## What still needs Studio or human oversight

- Building and visually inspecting 3D environments and assets.
- Playtesting physics, replication, UI, camera, mobile controls, and real player experience.
- Testing multiplayer behavior with multiple clients or real testers.
- Reviewing AI-generated assets and scripts for quality, security, originality, and performance.
- Final approval of the live release and monetization settings.

Roblox's TestService can run Luau tests during Studio playtests, but its APIs are not available in live published servers. Headless Studio is early access and has known testing limitations, so CI must not claim to replace full Studio playtesting.

## Implementation phases

### Phase 0 — Stabilize the current repository
- Correct README status so it reflects the selected provisional concept and current scaffold.
- Pin Rojo and Luau tool versions.
- Add a real Rojo build job; the current workflow only runs lightweight Python scaffold checks.
- Add Luau formatting, linting, and type-checking where compatible.
- Preserve build artifacts for review.

### Phase 1 — Make the prototype playable
- Complete server/client architecture and client UI.
- Build the facility map and anomaly interactions.
- Add robust round state, player joining/leaving, validation, scoring, and debrief.
- Add server-authoritative gameplay and anti-exploit checks.
- Add Studio TestService tests and a manual multiplayer test checklist.
- Do not monetize or publish to production yet.

### Phase 2 — Connect AI to Studio
- Install/update Roblox Studio and enable its MCP server.
- Connect one MCP-capable local AI client.
- Verify read, edit, Luau execution, playtest, console inspection, and screenshot capture.
- Keep Git as source of truth; reconcile Studio changes back into the repository.
- Evaluate headless Studio access if the account is accepted into the early-access program.
- Evaluate Ropilot only as an optional tool after comparing its free limits and data handling.

### Phase 3 — Automate safe deployment
- Create a Roblox experience and identify its Universe ID and Place ID.
- Create a user-owned Open Cloud key restricted to that experience and publishing permission.
- Add it as a repository secret; never print it in logs.
- Add a manually triggered deployment workflow with a clear confirmation input and post-upload operation polling.
- Test first with a private/unlisted test experience or an unpublished save where supported.
- Keep production publishing behind explicit approval.

### Phase 4 — Operate and improve
- Collect legitimate analytics and qualitative player feedback.
- Use scheduled reports to identify retention, onboarding, crashes, and performance problems.
- Let the AI prepare ranked improvements and code changes in branches.
- Run CI and Studio playtests before approving a release.
- Review Creator Rewards and monetization rules in Creator Hub before enabling any monetization.

## Current project status (2026-12-30)

- Opportunity research and a provisional design exist for **Night Shift: Signal Desk**.
- The repository contains an initial Luau server scaffold and Rojo mapping.
- The server scaffold is not a complete playable game: it has no finished client UI, facility map, or full gameplay loop.
- The current GitHub Actions workflow only runs Python scaffold checks. It does not build a Roblox place, lint/type-check Luau, or playtest.
- The latest observed Actions run (run #8, commit `44885ba`) was still queued at the time of review. Do not report it as passed.
- No Roblox experience has been connected to an Open Cloud publishing workflow.
- No automated production publishing is configured.
- No game has been published.

## Acceptance criteria for calling the automation plan implemented

- A clean GitHub push builds a Roblox place artifact and passes static checks.
- A Studio MCP agent can open the project, make a small change, run a playtest, inspect errors, and commit the verified result.
- Studio-dependent checks and limitations are clearly reported rather than silently skipped.
- A manually approved deployment uploads the exact reviewed artifact to the intended Roblox place and verifies completion.
- Secrets are scoped and never exposed to build logs or pull-request code.
- The workflow remains within the $0 recurring budget, or clearly flags any step that would incur a cost.
