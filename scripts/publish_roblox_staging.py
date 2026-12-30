#!/usr/bin/env python3
"""Publish the built place to the private staging experience and return its version."""

import json
import os
import secrets
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path


ASSETS_API = "https://apis.roblox.com/assets/v1"
PUBLISH_TIMEOUT_SECONDS = 180


def api_request(method, url, api_key, data=None, content_type=None):
    headers = {"x-api-key": api_key, "Accept": "application/json"}
    if content_type:
        headers["Content-Type"] = content_type
    deadline = time.monotonic() + 45
    delay = 1

    while True:
        request = urllib.request.Request(url, data=data, headers=headers, method=method)
        try:
            with urllib.request.urlopen(request, timeout=30) as response:
                raw = response.read()
                return json.loads(raw.decode("utf-8")) if raw else {}
        except urllib.error.HTTPError as exc:
            if exc.code in (429, 500, 502, 503, 504) and time.monotonic() < deadline:
                time.sleep(delay)
                delay = min(delay * 2, 8)
                continue
            detail = exc.read().decode("utf-8", errors="replace")
            raise RuntimeError(f"Roblox Assets API {method} failed ({exc.code}): {detail}") from exc
        except urllib.error.URLError as exc:
            if time.monotonic() < deadline:
                time.sleep(delay)
                delay = min(delay * 2, 8)
                continue
            raise RuntimeError(f"Roblox Assets API request failed: {exc}") from exc


def multipart_place(place_id, place_file):
    boundary = "----RobloxStaging" + secrets.token_hex(16)
    metadata = json.dumps({
        "assetId": int(place_id),
        "assetType": "Place",
        "published": True,
    }).encode("utf-8")
    file_bytes = place_file.read_bytes()

    body = b"".join([
        f"--{boundary}\r\n".encode(),
        b'Content-Disposition: form-data; name="request"\r\n',
        b"Content-Type: application/json; charset=utf-8\r\n\r\n",
        metadata,
        b"\r\n",
        f"--{boundary}\r\n".encode(),
        b'Content-Disposition: form-data; name="fileContent"; filename="RobloxAIStudio.rbxlx"\r\n',
        b"Content-Type: application/xml\r\n\r\n",
        file_bytes,
        b"\r\n",
        f"--{boundary}--\r\n".encode(),
    ])
    return body, f"multipart/form-data; boundary={boundary}"


def main():
    api_key = os.environ.get("ROBLOX_STAGING_PUBLISH_API_KEY", "").strip()
    place_id = os.environ.get("ROBLOX_STAGING_PLACE_ID", "").strip()
    place_path = Path(os.environ.get("ROBLOX_STAGING_PLACE_FILE", "dist/RobloxAIStudio.rbxlx"))

    if not api_key or not place_id:
        raise RuntimeError("Missing ROBLOX_STAGING_PUBLISH_API_KEY or ROBLOX_STAGING_PLACE_ID.")
    if not place_id.isdigit():
        raise RuntimeError("ROBLOX_STAGING_PLACE_ID must contain only digits.")
    if not place_path.is_file():
        raise RuntimeError(f"Built place artifact not found: {place_path}")

    body, content_type = multipart_place(place_id, place_path)
    operation = api_request(
        "PATCH",
        f"{ASSETS_API}/assets/{place_id}",
        api_key,
        data=body,
        content_type=content_type,
    )
    operation_path = operation.get("path", "")
    operation_id = operation_path.rsplit("/", 1)[-1] if operation_path else ""
    if not operation_id:
        raise RuntimeError(f"Roblox did not return a publish operation ID: {operation!r}")

    deadline = time.monotonic() + PUBLISH_TIMEOUT_SECONDS
    while time.monotonic() < deadline:
        current = api_request(
            "GET",
            f"{ASSETS_API}/operations/{operation_id}",
            api_key,
        )
        if current.get("done") is True:
            if current.get("error"):
                raise RuntimeError(f"Staging publish failed: {current['error']}")
            response = current.get("response") or {}
            if response.get("isPublished") is not True:
                raise RuntimeError(f"Roblox operation completed without publishing: {current!r}")
            version = str(response.get("revisionId", "")).strip()
            if not version or not version.isdigit():
                raise RuntimeError(f"Roblox did not return a valid place version: {response!r}")
            output_path = os.environ.get("GITHUB_OUTPUT")
            if output_path:
                with open(output_path, "a", encoding="utf-8") as output:
                    output.write(f"place_version={version}\n")
            print(f"Private staging publish succeeded. Place version: {version}")
            return 0
        time.sleep(3)

    raise RuntimeError("Timed out waiting for Roblox to finish publishing the staging place.")


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(f"Private staging publish failed: {exc}", file=sys.stderr)
        raise SystemExit(1)
