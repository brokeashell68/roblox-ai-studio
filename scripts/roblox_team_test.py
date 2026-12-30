#!/usr/bin/env python3
"""Run a smoke test against the latest published private staging place via Roblox Game Server API."""

import json
import os
import sys
import time
import urllib.error
import urllib.request


BASE_URL = "https://apis.roblox.com/game-runtime/v1"
SERVER_TIMEOUT_SECONDS = 120
POLL_INTERVAL_SECONDS = 2

SMOKE_SCRIPT = r'''
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerScriptService = game:GetService("ServerScriptService")
local world = workspace:WaitForChild("ExpeditionWorld", 30)
assert(world, "Expedition world was not generated")
local headquarters = world:FindFirstChild("Headquarters")
local station = world:FindFirstChild("SunkenStation")
assert(headquarters and station, "Headquarters or Sunken Station missing")
local departurePod = headquarters:FindFirstChild("DeparturePod")
local arrivalPod = station:FindFirstChild("ArrivalPod")
assert(departurePod and arrivalPod, "Transport pods missing")
local seats = 0
for _, item in ipairs(departurePod:GetChildren()) do
    if item:IsA("Seat") then seats += 1 end
end
assert(seats == 4, "Departure pod must have four seats")
local relay = station:FindFirstChild("RelayCore")
assert(relay and relay:FindFirstChild("RestoreRelayPrompt"), "Relay objective prompt missing")
local extraction = station:FindFirstChild("ExtractionBeacon")
assert(extraction and extraction:FindFirstChild("ExtractionPrompt"), "Extraction prompt missing")
local remotes = ReplicatedStorage:WaitForChild("Remotes", 10)
assert(remotes, "Remotes folder missing")
for _, name in ipairs({ "ExpeditionState", "GetExpeditionState", "ChooseContract", "SetReady" }) do
    assert(remotes:FindFirstChild(name), name .. " remote missing")
end
local services = ServerScriptService:WaitForChild("Server"):WaitForChild("Services")
assert(services:FindFirstChild("WorldBuilder") and services:FindFirstChild("ExpeditionService"), "Expedition services missing")
print("EXPEDITION_TEAM_TEST_SMOKE_OK")
return { headquartersExists = true, sunkenStationExists = true, crewSeats = seats, relayObjectiveExists = true, extractionExists = true }
'''


def request(method, path, api_key, payload=None, retry_registration=False):
    url = f"{BASE_URL}{path}"
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    headers = {"x-api-key": api_key, "Accept": "application/json"}
    if data is not None:
        headers["Content-Type"] = "application/json"

    deadline = time.monotonic() + (60 if retry_registration else 20)
    delay = 1
    while True:
        req = urllib.request.Request(url, data=data, headers=headers, method=method)
        try:
            with urllib.request.urlopen(req, timeout=30) as response:
                raw = response.read()
                return json.loads(raw.decode("utf-8")) if raw else {}
        except urllib.error.HTTPError as exc:
            if exc.code in (404, 429, 503) and time.monotonic() < deadline:
                time.sleep(delay)
                delay = min(delay * 2, 8)
                continue
            detail = exc.read().decode("utf-8", errors="replace")
            raise RuntimeError(f"Roblox API {method} {path} failed ({exc.code}): {detail}") from exc
        except urllib.error.URLError as exc:
            if time.monotonic() < deadline:
                time.sleep(delay)
                delay = min(delay * 2, 8)
                continue
            raise RuntimeError(f"Roblox API request failed: {exc}") from exc


def main():
    api_key = os.environ.get("ROBLOX_STAGING_OPEN_CLOUD_API_KEY", "").strip()
    universe_id = os.environ.get("ROBLOX_STAGING_UNIVERSE_ID", "").strip()
    place_id = os.environ.get("ROBLOX_STAGING_PLACE_ID", "").strip()
    place_version = os.environ.get("ROBLOX_STAGING_PLACE_VERSION", "").strip()
    configured = {
        "ROBLOX_STAGING_OPEN_CLOUD_API_KEY": api_key,
        "ROBLOX_STAGING_UNIVERSE_ID": universe_id,
        "ROBLOX_STAGING_PLACE_ID": place_id,
    }
    present = [name for name, value in configured.items() if value]
    if not present:
        print("Staging smoke test skipped: private staging is not configured.")
        return 0
    missing = [name for name, value in configured.items() if not value]
    if missing:
        raise RuntimeError("Incomplete staging configuration; missing: " + ", ".join(missing))

    if place_version and not place_version.isdigit():
        raise RuntimeError("ROBLOX_STAGING_PLACE_VERSION must contain only digits.")

    root = f"/universes/{universe_id}/places/{place_id}"
    server_collection = f"{root}/versions/{place_version}/game-servers" if place_version else f"{root}/game-servers"
    job_id = None
    failed = False
    try:
        server = request(
            "POST",
            server_collection,
            api_key,
            {"serverType": "TEAM_TEST"},
        )
        server_path = server.get("path", "")
        job_id = server_path.rsplit("/", 1)[-1] if server_path else None
        if not job_id:
            raise RuntimeError(f"Roblox did not return a GameServer path: {server!r}")

        # Task endpoints are keyed by the job ID and use the non-versioned route.
        task_root = f"{root}/game-servers/{job_id}"
        task = request(
            "POST",
            f"{task_root}/tasks",
            api_key,
            {"script": SMOKE_SCRIPT, "timeoutSeconds": 90},
            retry_registration=True,
        )
        task_path = task.get("path", "")
        task_id = task_path.rsplit("/", 1)[-1] if task_path else None
        if not task_id:
            raise RuntimeError(f"Roblox did not return a task path: {task!r}")

        deadline = time.monotonic() + SERVER_TIMEOUT_SECONDS
        while time.monotonic() < deadline:
            current = request(
                "GET",
                f"{task_root}/tasks/{task_id}",
                api_key,
                retry_registration=True,
            )
            state = str(current.get("state", "")).upper()
            if state in {"COMPLETE", "COMPLETED", "SUCCEEDED"}:
                break
            if state in {"FAILED", "CANCELLED", "ERROR"}:
                raise RuntimeError(f"Roblox smoke task {state}: {current.get('error')}")
            time.sleep(POLL_INTERVAL_SECONDS)
        else:
            raise RuntimeError("Timed out waiting for Roblox Team Test smoke task")

        logs = request(
            "GET",
            f"{task_root}/tasks/{task_id}/logs",
            api_key,
            retry_registration=True,
        )
        entries = logs.get("gameServerLogs", [])
        messages = [entry.get("message", "") for entry in entries]
        if not any("NIGHT_SHIFT_TEAM_TEST_SMOKE_OK" in message for message in messages):
            raise RuntimeError(f"Smoke test success marker missing. Logs: {messages!r}")
        errors = [entry for entry in entries if entry.get("severity") == 3]
        if errors:
            raise RuntimeError(f"Roblox Team Test emitted errors: {errors!r}")

        output = current.get("output", {})
        print("Roblox Team Test smoke test passed.")
        print(json.dumps(output, indent=2))
        return 0
    except Exception as exc:
        failed = True
        print(f"Roblox Team Test smoke test failed: {exc}", file=sys.stderr)
        return 1
    finally:
        if job_id:
            try:
                request("DELETE", f"{server_collection}/{job_id}", api_key)
                print("Stopped temporary Roblox Team Test server.")
            except Exception as exc:
                print(f"Warning: could not stop Team Test server automatically: {exc}", file=sys.stderr)
                if not failed:
                    print("The server should auto-stop after its idle timeout.", file=sys.stderr)


if __name__ == "__main__":
    raise SystemExit(main())
