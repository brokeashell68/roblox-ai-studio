# Expedition Recovery

An AI-assisted Roblox cooperative exploration and recovery game. GitHub stores Luau source and runs automated checks/builds; Roblox Studio is the visual editor and playtesting environment.

## Current direction

Players work for an independent recovery organisation. Crews choose contracts, board a four-seat transport pod, and deploy together only after every crew member is ready.

The first playable slice is intentionally small:
- A stylised operations headquarters with a contract board and transport pod.
- A shared ready check; no player can launch while another crew member is unready.
- A short black-screen transport transition and a brief arrival-pod hatch sequence.
- One expedition location: Sunken Station.
- One objective: restore the station relay.
- A return/extraction interaction that brings the crew back to headquarters.

The target visual direction is polished, stylised Roblox art: coherent materials, strong silhouettes, intentional lighting, atmospheric depth and readable spaces. Avoid generic free-model clutter and photorealism.

## Development loop

1. Edit Luau source in a feature branch.
2. Validate Python contracts, compile Luau, and build the place with Rojo in GitHub Actions.
3. After a successful push to `main`, the private staging workflow publishes the build and runs version-pinned Team Test when `ROBLOX_STAGING_ENABLED=true`, both staging IDs are configured, and both scoped Roblox API-key secrets are present. Changing the opt-in variable does not rerun an older workflow; a new push to `main` is required.
4. Open the generated Roblox place artifact in Roblox Studio.
5. Playtest multiplayer, UI, camera, lighting, movement and performance in Studio.
6. Merge only after checks pass. Production publishing remains disabled.

## Repository layout

- game/src/shared — shared configuration.
- game/src/server — server-authoritative world, contract, pod and expedition systems.
- game/src/client — expedition HUD and client presentation.
- default.project.json — Rojo mapping.
- tests — project and staging contract tests.
- .github/workflows/validate.yml — CI, Luau compilation, Rojo build and optional private staging test.

## Security and publishing

Never commit Roblox cookies, API keys or access tokens. Staging publishing is limited to a separate private experience and requires dedicated scoped credentials. Production publishing remains disabled until a target experience, staging proof, backups and rollback are established.
