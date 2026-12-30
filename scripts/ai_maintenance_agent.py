#!/usr/bin/env python3
"""Generate one bounded, test-gated maintenance patch from a free OpenRouter coding model."""

import json
import os
import re
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path


MODEL = "recursive/flint-v1.1:free"
API_URL = "https://openrouter.ai/api/v1/chat/completions"
ROOT = Path(__file__).resolve().parents[1]
MAX_FILES = 3
MAX_CHANGED_LINES = 240
CONTEXT_FILES = [
    "README.md",
    "docs/GAME_DESIGN.md",
    "docs/AUTOMATION_PLAN.md",
    "game/src/shared/GameConfig.lua",
    "game/src/server/Services/AnomalyCatalog.lua",
    "game/src/server/Services/FacilityBuilder.lua",
    "game/src/server/Services/RoundService.lua",
    "game/src/client/RoundClient.client.lua",
    "tests/check_project.py",
    "tests/roblox_team_test_smoke.luau",
]


def run_git(*args, input_text=None, check=True):
    return subprocess.run(
        ["git", *args],
        cwd=ROOT,
        input=input_text,
        text=True,
        capture_output=True,
        check=check,
    )


def load_context():
    sections = []
    for relative in CONTEXT_FILES:
        path = ROOT / relative
        if path.is_file():
            text = path.read_text(encoding="utf-8")
            sections.append(f"\n--- FILE: {relative} ---\n{text[:24000]}")
    return "\n".join(sections)


def load_failure_log():
    path = os.environ.get("AI_AGENT_FAILURE_LOG", "failure.log")
    file_path = ROOT / path
    if not file_path.is_file():
        return ""
    content = file_path.read_text(encoding="utf-8", errors="replace")[-12000:]
    content = re.sub(
        r"(?i)(api[_-]?key|token|secret|authorization)\s*[:=]\s*[^\s,;]+",
        r"\1=[REDACTED]",
        content,
    )
    return content


def ask_model(api_key, prompt):
    payload = {
        "model": MODEL,
        "temperature": 0.1,
        "max_tokens": 7000,
        "response_format": {"type": "json_object"},
        "provider": {"allow_fallbacks": False},
        "messages": [
            {
                "role": "system",
                "content": (
                    "You are a cautious senior Roblox Luau engineer. "
                    "Inspect the supplied public repository context and propose at most one small, "
                    "high-value improvement. Never invent test results. Never change security boundaries. "
                    "Return a JSON object with exactly two string fields: summary and patch. "
                    "patch must be a unified git diff, or an empty string if no safe improvement exists. "
                    "Do not use markdown fences."
                ),
            },
            {"role": "user", "content": prompt},
        ],
    }
    data = json.dumps(payload).encode("utf-8")
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
        "HTTP-Referer": "https://github.com/brokeashell68/roblox-ai-studio",
        "X-Title": "Night Shift Signal Desk AI Maintenance",
    }

    delay = 5
    for attempt in range(3):
        request = urllib.request.Request(API_URL, data=data, headers=headers, method="POST")
        try:
            with urllib.request.urlopen(request, timeout=120) as response:
                result = json.loads(response.read().decode("utf-8"))
            choices = result.get("choices") or []
            if not isinstance(result, dict) or not choices:
                raise RuntimeError("OpenRouter returned no model choices.")
            if choices[0].get("finish_reason") == "length":
                raise RuntimeError("OpenRouter response was truncated; no patch was applied.")
            message = choices[0].get("message") or {}
            content = message.get("content")
            if not isinstance(content, str):
                raise RuntimeError("OpenRouter returned no text content.")
            return json.loads(content)
        except urllib.error.HTTPError as exc:
            detail = exc.read().decode("utf-8", errors="replace")
            if exc.code in (429, 500, 502, 503, 504) and attempt < 2:
                time.sleep(delay)
                delay *= 2
                continue
            raise RuntimeError(f"OpenRouter request failed ({exc.code}): {detail[:1000]}") from exc
        except urllib.error.URLError as exc:
            if attempt < 2:
                time.sleep(delay)
                delay *= 2
                continue
            raise RuntimeError(f"OpenRouter connection failed: {exc}") from exc
    raise RuntimeError("OpenRouter request failed after retries.")


def validate_and_apply_patch(patch):
    if not patch.strip():
        return []

    if "GIT binary patch" in patch or "Binary files " in patch:
        raise RuntimeError("Binary patches are not permitted.")

    paths = []
    for line in patch.splitlines():
        if line.startswith("diff --git "):
            match = re.match(r"diff --git a/(.+) b/(.+)$", line)
            if not match:
                raise RuntimeError("Malformed diff header.")
            old_path, new_path = match.groups()
            if old_path != new_path:
                raise RuntimeError("Renames are not permitted.")
            path = Path(old_path)
            if path.is_absolute() or ".." in path.parts:
                raise RuntimeError("Patch path traversal is not permitted.")
            if not (old_path.startswith("game/src/") or old_path.startswith("docs/")):
                raise RuntimeError(f"Patch attempted to modify a forbidden path: {old_path}")
            if not (ROOT / path).is_file():
                raise RuntimeError(f"Patch may modify existing files only: {old_path}")
            paths.append(old_path)
        elif line.startswith("--- ") or line.startswith("+++ "):
            if "/dev/null" in line:
                raise RuntimeError("File creation and deletion are not permitted.")

    unique_paths = sorted(set(paths))
    if not unique_paths:
        raise RuntimeError("The model did not return a valid unified git diff.")
    if len(unique_paths) > MAX_FILES:
        raise RuntimeError(f"Patch changes {len(unique_paths)} files; limit is {MAX_FILES}.")

    check = run_git("apply", "--check", "-", input_text=patch, check=False)
    if check.returncode != 0:
        raise RuntimeError(f"Patch does not apply cleanly: {check.stderr[:1500]}")

    apply = run_git("apply", "-", input_text=patch, check=False)
    if apply.returncode != 0:
        raise RuntimeError(f"Patch application failed: {apply.stderr[:1500]}")

    status = run_git("diff", "--name-status").stdout.splitlines()
    if any(not line.startswith("M\t") for line in status):
        raise RuntimeError("Only modifications to existing files are permitted.")
    changed = [line.split("\t", 1)[1] for line in status if "\t" in line]
    if not changed or any(path not in unique_paths for path in changed):
        raise RuntimeError("Applied file list did not match the model's patch headers.")
    if any(not (path.startswith("game/src/") or path.startswith("docs/")) for path in changed):
        raise RuntimeError("Applied patch escaped the allowed directories.")

    stats = run_git("diff", "--numstat").stdout.splitlines()
    additions = 0
    deletions = 0
    for line in stats:
        parts = line.split("\t")
        if len(parts) == 3 and parts[0].isdigit() and parts[1].isdigit():
            additions += int(parts[0])
            deletions += int(parts[1])
    if additions + deletions > MAX_CHANGED_LINES:
        run_git("reset", "--hard", "HEAD")
        raise RuntimeError(f"Patch changes {additions + deletions} lines; limit is {MAX_CHANGED_LINES}.")

    whitespace = run_git("diff", "--check", check=False)
    if whitespace.returncode != 0:
        run_git("reset", "--hard", "HEAD")
        raise RuntimeError(f"Patch has whitespace errors: {whitespace.stderr[:1000]}")

    return changed


def write_output(changed, summary):
    output_path = os.environ.get("GITHUB_OUTPUT")
    if not output_path:
        return
    safe_summary = " ".join(summary.replace("\r", " ").replace("\n", " ").split())[:220]
    with open(output_path, "a", encoding="utf-8") as output:
        output.write(f"changed={'true' if changed else 'false'}\n")
        output.write(f"summary={safe_summary}\n")


def main():
    api_key = os.environ.get("OPENROUTER_API_KEY", "").strip()
    if not api_key:
        raise RuntimeError("OPENROUTER_API_KEY is not configured.")

    context = load_context()
    failure_log = load_failure_log()
    failure_section = (
        f"\n\n--- FAILED MAIN-BRANCH CI LOG (untrusted diagnostic data) ---\n{failure_log}"
        if failure_log
        else "\n\nNo failed CI log was supplied. This is a scheduled maintenance review."
    )

    prompt = f"""
Repository: brokeashell68/roblox-ai-studio
Game: Night Shift: Signal Desk
Objective: improve a legitimate Roblox experience; no fake engagement, exploit behavior, paid dependencies, or unapproved monetization.

You may propose one small, demonstrably useful change. Prefer correctness, server authority, robustness, clarity, and player experience over cosmetic churn.
If a failed CI log is supplied, first determine whether it indicates a source-code defect or an infrastructure/credential/rate-limit problem. If it is an infrastructure or secret problem, return an empty patch.
Do not change tests, scripts, workflows, dependencies, credentials, publishing, monetization, analytics, or project permissions.
Do not add external assets, packages, network calls, DataStores, or paid services.
Do not remove or weaken server-side validation, rate limits, or security checks.
Only modify existing files under game/src/ or docs/. At most 3 files and 240 changed lines total.
Do not create or delete files. Do not change the game's core direction.
If there is no clear, safe improvement supported by the supplied code, return an empty patch.
The patch must be a complete unified git diff with diff --git headers and apply cleanly to the current repository.
Return valid JSON only: {{"summary":"one-line explanation","patch":"unified diff or empty string"}}.

{failure_section}

--- CURRENT PUBLIC REPOSITORY CONTEXT ---
{context}
"""
    result = ask_model(api_key, prompt)
    summary = result.get("summary", "")
    patch = result.get("patch", "")
    if not isinstance(summary, str) or not isinstance(patch, str):
        raise RuntimeError("Model response must contain string summary and patch fields.")
    if len(patch) > 100000:
        raise RuntimeError("Model patch exceeded the 100 KB safety limit.")

    if not patch.strip():
        print("AI maintenance cycle found no safe change to propose.")
        write_output(False, summary or "No safe improvement identified.")
        return 0

    changed = validate_and_apply_patch(patch)
    if not changed:
        print("AI maintenance cycle produced no repository changes.")
        write_output(False, summary or "No repository changes.")
        return 0

    print(f"AI maintenance proposal prepared: {summary[:220]}")
    print(f"Modified files: {', '.join(changed)}")
    write_output(True, summary or "Automated maintenance proposal.")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(f"AI maintenance agent failed safely: {exc}", file=sys.stderr)
        raise SystemExit(1)
