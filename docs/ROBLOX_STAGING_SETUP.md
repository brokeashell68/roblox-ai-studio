# Private Roblox staging and cloud smoke tests

This setup is optional. It enables GitHub Actions to run a real Roblox server smoke test without opening Roblox Studio or keeping the PC on.

## What it does

The workflow uses Roblox's Game Server API to:

1. Start a temporary `TEAM_TEST` server for the private staging experience.
2. Execute `tests/roblox_team_test_smoke.luau` on that server.
3. Check the facility, spawn, remotes, anomaly prop changes, and active round state.
4. Read task logs and fail on errors.
5. Stop the temporary server.

It never starts a `TEAM_CREATE` server, saves changes, or publishes anything. The API is currently experimental/beta and may change. See the [official Creator Hub API reference](https://create.roblox.com/docs/cloud/reference/features/luau-execution) and [Roblox's beta announcement](https://devforum.roblox.com/t/beta-game-server-apis-for-team-test-and-team-create/5035788).

## One-time Roblox setup

1. In Roblox Studio, use **File → Publish to Roblox As...** and create a separate experience named **Night Shift: Signal Desk - Staging**. Do not use an existing public production experience.
2. Keep the staging experience private. Do not enable public access or monetization.
3. In Creator Dashboard, open **Creations → Experiences**, select the staging experience, and copy its Universe ID and Start Place ID.
4. Open **Creator Dashboard → Credentials** and create an API key named `GitHub Actions - Staging Team Test`.
5. Restrict the key to the staging universe only. Grant only the **Luau Execution Session** read and write permissions. Do not grant publishing, universe-write, DataStore, or unrelated permissions.
6. In the GitHub repository, open **Settings → Secrets and variables → Actions**.
7. Add this repository secret:
   - `ROBLOX_STAGING_OPEN_CLOUD_API_KEY` — paste the new API key directly into the GitHub secret field. Never paste it into chat or commit it to the repository.
8. Add these repository variables:
   - `ROBLOX_STAGING_UNIVERSE_ID` — the staging Universe ID.
   - `ROBLOX_STAGING_PLACE_ID` — the staging Start Place ID.

The API key is used only by the main-branch Team Test job. Pull-request jobs do not receive it. The runner uses `TEAM_TEST`, whose task scripts do not receive forwarded Open Cloud scopes.

## Important version limitation

The Team Test job starts the **latest published staging version**. It does not automatically publish the current GitHub artifact. Until a separately approved staging-deploy workflow is implemented, publish the reviewed artifact to the private staging experience manually before relying on the runtime result for that code revision.

The automated build and Luau compiler checks run on every pull request and main push even when staging is not configured. The Team Test job is skipped until both staging ID variables are present.

## What this test does not prove

- It does not launch real player clients.
- It does not verify the rendered HUD, camera, touch input, gamepad input, physics interactions, or multiplayer synchronization.
- It does not replace Studio playtesting before a public release.

The separate Luau Execution API can inspect a published place DataModel, but its tasks do not automatically run the place's server/local scripts or physics simulation, and their DataModel changes are not persisted. The Game Server API is the better fit for this server-startup smoke test.

## Cleanup and limits

The runner always attempts to stop the temporary Team Test server. Roblox also stops servers after three minutes without activity. A place supports up to five concurrent Team Test servers; server starts are limited to one per second and twelve per minute, while other requests are limited to 45 per minute. Avoid parallel runs for the same staging place.
