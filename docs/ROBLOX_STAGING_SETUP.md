# Private Roblox staging and cloud smoke tests

This one-time setup enables GitHub Actions to publish builds to a separate private staging experience and run real Roblox server smoke tests without opening Roblox Studio or keeping the PC on.

## What it does

After the normal Python, Luau, and Rojo checks pass on a push to `main`, the workflow:

1. Publishes the exact `.rbxlx` build to the separate private staging place using Roblox's Assets API.
2. Polls the publish operation and captures the new place version.
3. Starts a temporary `TEAM_TEST` server pinned to that exact version.
4. Executes `tests/roblox_team_test_smoke.luau` on that server.
5. Checks the Expedition Recovery headquarters and Sunken Station, four crew seats, relay and extraction prompts, remotes, and expedition services.
6. Reads task logs and fails on errors.
7. Stops the temporary server.

This publishes new versions only inside the separate private staging experience. It never changes the experience's privacy settings, starts a `TEAM_CREATE` server, or publishes to production. The Game Server API is experimental/beta and may change. See the [official Creator Hub API reference](https://create.roblox.com/docs/cloud/reference/features/luau-execution), [Roblox's beta announcement](https://devforum.roblox.com/t/beta-game-server-apis-for-team-test-and-team-create/5035788), and [official place-publishing guide](https://create.roblox.com/docs/cloud/guides/usage-place-publishing).

## One-time Roblox setup

1. Keep the existing **Expedition Recovery - Staging** experience private. Do not enable public access or monetization.
2. Its IDs are Universe ID `10797929596` and Start Place ID `104240856667291`; the matching GitHub Actions repository variables should already be saved. Do not create another experience or change its privacy.
3. Open **Creator Dashboard → Credentials** and create two API keys under your user account (not a group account).
4. Create a publishing key named `GitHub Actions - Private Staging Publish`. Restrict it to the staging universe and grant only the **Publish** operation (`universe:publish`). Do not grant unrelated permissions.
5. Create a Team Test key named `GitHub Actions - Private Staging Test`. Restrict it to the same staging universe and grant only **Luau Execution Session** read and write permissions (`universe.place.luau-execution-session:read` and `:write`). Do not grant publishing, DataStore, or unrelated permissions.
6. In the GitHub repository, open **Settings → Secrets and variables → Actions**.
7. Add these repository secrets:
   - `ROBLOX_STAGING_PUBLISH_API_KEY` — the publishing key.
   - `ROBLOX_STAGING_OPEN_CLOUD_API_KEY` — the Team Test key.

   Paste each key directly into its GitHub secret field. Never paste either key into chat or commit it to the repository.

The two keys are used only by the main-branch private staging job. Pull-request jobs do not receive either key. The publishing key can publish only to the private staging universe. The Team Test runner uses `TEAM_TEST`, whose task scripts do not receive forwarded Open Cloud scopes. The staging job stays disabled until you add the repository variable `ROBLOX_STAGING_ENABLED=true` after both secrets and both ID variables are saved.

## Version and privacy behavior

Every successful main-branch build is published to the separate staging place, and the Team Test server is started against the exact returned place version. This is automatic only after you deliberately configure both staging ID variables, both scoped secrets, and the explicit opt-in repository variable `ROBLOX_STAGING_ENABLED=true`. The staging experience must remain private. The publishing key is scoped to that staging universe and cannot publish to a separate production universe.

The automated build and Luau compiler checks run on every pull request and main push even when staging is not configured. The private staging publish-and-test job is skipped until `ROBLOX_STAGING_ENABLED=true`, both staging ID variables, and both scoped secrets are configured. Add the enable variable only after both API-key secrets have been saved.

## What this test does not prove

- It does not launch real player clients.
- It does not verify the rendered HUD, camera, touch input, gamepad input, physics interactions, or multiplayer synchronization.
- It does not replace Studio playtesting before a public release.

The separate Luau Execution API can inspect a published place DataModel, but its tasks do not automatically run the place's server/local scripts or physics simulation, and their DataModel changes are not persisted. The Game Server API is the better fit for this server-startup smoke test.

## Cleanup and limits

The runner always attempts to stop the temporary Team Test server. Roblox also stops servers after three minutes without activity. A place supports up to five concurrent Team Test servers; server starts are limited to one per second and twelve per minute, while other requests are limited to 45 per minute. Avoid parallel runs for the same staging place.
