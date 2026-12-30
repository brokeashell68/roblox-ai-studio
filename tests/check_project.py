import importlib.util
import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def load_module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class ProjectScaffoldTests(unittest.TestCase):
    def test_rojo_project_is_valid_json_and_maps_runtime_services(self):
        project = json.loads((ROOT / "default.project.json").read_text(encoding="utf-8"))
        self.assertEqual(project["name"], "RobloxAIStudio")
        tree = project["tree"]
        self.assertEqual(tree["ReplicatedStorage"]["Shared"]["$path"], "game/src/shared")
        self.assertEqual(tree["ServerScriptService"]["Server"]["$path"], "game/src/server")
        self.assertEqual(
            tree["StarterPlayer"]["StarterPlayerScripts"]["$path"],
            "game/src/client",
        )

    def test_required_runtime_files_exist(self):
        required = [
            ROOT / "game/src/shared/GameConfig.lua",
            ROOT / "game/src/server/Bootstrap.server.lua",
            ROOT / "game/src/server/Services/AnomalyCatalog.lua",
            ROOT / "game/src/server/Services/FacilityBuilder.lua",
            ROOT / "game/src/server/Services/RoundService.lua",
            ROOT / "game/src/client/RoundClient.client.lua",
            ROOT / "tests/roblox_team_test_smoke.luau",
            ROOT / "scripts/roblox_team_test.py",
            ROOT / "scripts/publish_roblox_staging.py",
            ROOT / "scripts/ai_maintenance_agent.py",
        ]
        for path in required:
            with self.subTest(path=str(path)):
                self.assertTrue(path.is_file())

    def test_anomaly_catalog_has_ten_server_side_scenarios(self):
        catalog = (ROOT / "game/src/server/Services/AnomalyCatalog.lua").read_text(encoding="utf-8")
        builder = (ROOT / "game/src/server/Services/FacilityBuilder.lua").read_text(encoding="utf-8")
        ids = re.findall(r'^\s+Id = "([a-z_]+)",$', catalog, re.MULTILINE)
        self.assertEqual(len(ids), 10)
        self.assertEqual(len(set(ids)), 10)
        for field in ("RoomId", "Category", "PublicHint"):
            self.assertIn(field, catalog)
        for anomaly_id in ids:
            with self.subTest(anomaly=anomaly_id):
                self.assertIn(f'anomalyId == "{anomaly_id}"', builder)

    def test_team_test_smoke_covers_all_ten_anomaly_mutations_and_resets(self):
        smoke = (ROOT / "tests/roblox_team_test_smoke.luau").read_text(encoding="utf-8")
        catalog = (ROOT / "game/src/server/Services/AnomalyCatalog.lua").read_text(encoding="utf-8")
        ids = re.findall(r'^\s+Id = "([a-z_]+)",$', catalog, re.MULTILINE)
        for anomaly_id in ids:
            with self.subTest(anomaly=anomaly_id):
                self.assertIn(f'ApplyAnomaly("{anomaly_id}")', smoke)
        self.assertGreaterEqual(smoke.count("reset()"), 10)

    def test_server_validates_reports_without_sending_answer_id(self):
        server = (ROOT / "game/src/server/Services/RoundService.lua").read_text(encoding="utf-8")
        self.assertIn("isAllowedOption", server)
        self.assertIn("GameConfig.ReportCooldownSeconds", server)
        self.assertIn("GameConfig.MaxMistakes", server)
        self.assertIn("payload.roomId == activeAnomaly.RoomId", server)
        self.assertIn("payload.categoryId == activeAnomaly.Category", server)
        self.assertNotIn("anomalyId = activeAnomaly.Id", server)

    def test_client_uses_server_remotes(self):
        client = (ROOT / "game/src/client/RoundClient.client.lua").read_text(encoding="utf-8")
        self.assertIn('WaitForChild("RoundStatus")', client)
        self.assertIn('WaitForChild("SubmitReport")', client)
        self.assertIn("InvokeServer", client)

    def test_round_diagnostics_do_not_expose_the_answer(self):
        server = (ROOT / "game/src/server/Services/RoundService.lua").read_text(encoding="utf-8")
        self.assertIn('SetAttribute("NightShiftPhase", phase)', server)
        self.assertIn('SetAttribute("NightShiftRemainingSeconds", remainingSeconds())', server)
        self.assertNotIn('SetAttribute("NightShiftAnomalyId"', server)

    def test_cloud_smoke_test_checks_real_facility_and_anomaly_props(self):
        smoke = (ROOT / "tests/roblox_team_test_smoke.luau").read_text(encoding="utf-8")
        for expected in ("NightShiftFacility", "WallClock", "OfficeChair", "VisitorBadgeBoard", "NIGHT_SHIFT_TEAM_TEST_SMOKE_OK"):
            self.assertIn(expected, smoke)

    def test_team_test_runner_skips_cleanly_when_unconfigured(self):
        env = os.environ.copy()
        for name in (
            "ROBLOX_STAGING_OPEN_CLOUD_API_KEY",
            "ROBLOX_STAGING_UNIVERSE_ID",
            "ROBLOX_STAGING_PLACE_ID",
        ):
            env.pop(name, None)
        result = subprocess.run(
            [sys.executable, str(ROOT / "scripts/roblox_team_test.py")],
            env=env,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("skipped", result.stdout.lower())

    def test_staging_publisher_is_private_place_scoped_and_polls_operation(self):
        publisher = (ROOT / "scripts/publish_roblox_staging.py").read_text(encoding="utf-8")
        self.assertIn('"assetType": "Place"', publisher)
        self.assertIn('"published": True', publisher)
        self.assertIn("/operations/", publisher)
        self.assertIn("place_version=", publisher)

    def test_staging_publisher_builds_valid_multipart_place_request(self):
        publisher = load_module(ROOT / "scripts/publish_roblox_staging.py", "staging_publisher")
        with tempfile.NamedTemporaryFile() as place_file:
            place_file.write(b"<roblox/>")
            place_file.flush()
            body, content_type = publisher.multipart_place("12345", Path(place_file.name))
        self.assertTrue(content_type.startswith("multipart/form-data; boundary="))
        self.assertIn(b'"assetId": 12345', body)
        self.assertIn(b'"published": true', body)
        self.assertIn(b'filename="RobloxAIStudio.rbxlx"', body)
        self.assertIn(b"<roblox/>", body)

    def test_staging_publisher_polls_and_exports_exact_place_version(self):
        publisher = load_module(ROOT / "scripts/publish_roblox_staging.py", "staging_publisher_main")
        with tempfile.TemporaryDirectory() as temp_dir:
            place_path = Path(temp_dir) / "place.rbxlx"
            output_path = Path(temp_dir) / "github-output.txt"
            place_path.write_bytes(b"<roblox/>")
            fake_responses = [
                {"path": "operations/op-123"},
                {"done": True, "response": {"revisionId": "42", "isPublished": True}},
            ]
            with patch.dict(os.environ, {
                "ROBLOX_STAGING_PUBLISH_API_KEY": "test-key",
                "ROBLOX_STAGING_PLACE_ID": "12345",
                "ROBLOX_STAGING_PLACE_FILE": str(place_path),
                "GITHUB_OUTPUT": str(output_path),
            }), patch.object(publisher, "api_request", side_effect=fake_responses) as api_call, patch.object(publisher.time, "sleep"):
                self.assertEqual(publisher.main(), 0)

            self.assertEqual(api_call.call_count, 2)
            self.assertEqual(api_call.call_args_list[0].args[0], "PATCH")
            self.assertIn("/assets/12345", api_call.call_args_list[0].args[1])
            self.assertEqual(api_call.call_args_list[1].args[0], "GET")
            self.assertIn("/operations/op-123", api_call.call_args_list[1].args[1])
            self.assertEqual(output_path.read_text(encoding="utf-8").strip(), "place_version=42")

    def test_team_test_runner_can_target_exact_published_version(self):
        runner = (ROOT / "scripts/roblox_team_test.py").read_text(encoding="utf-8")
        self.assertIn('versions/{place_version}/game-servers', runner)
        self.assertIn('ROBLOX_STAGING_PLACE_VERSION', runner)

    def test_team_test_runner_uses_exact_version_and_cleans_up_server(self):
        runner = load_module(ROOT / "scripts/roblox_team_test.py", "team_test_runner")
        calls = []

        def fake_request(method, path, api_key, payload=None, retry_registration=False):
            calls.append((method, path))
            if method == "POST" and path.endswith("/versions/17/game-servers"):
                return {"path": "universes/1/places/2/versions/17/game-servers/job-abc"}
            if method == "POST" and path.endswith("/game-servers/job-abc/tasks"):
                return {"path": "universes/1/places/2/game-servers/job-abc/tasks/task-xyz"}
            if method == "GET" and path.endswith("/tasks/task-xyz"):
                return {"state": "COMPLETE", "output": {"results": ["ok"]}}
            if method == "GET" and path.endswith("/tasks/task-xyz/logs"):
                return {"gameServerLogs": [{"message": "NIGHT_SHIFT_TEAM_TEST_SMOKE_OK", "severity": 0}]}
            if method == "DELETE" and path.endswith("/versions/17/game-servers/job-abc"):
                return {}
            raise AssertionError(f"Unexpected API call: {method} {path}")

        with patch.dict(os.environ, {
            "ROBLOX_STAGING_OPEN_CLOUD_API_KEY": "test-key",
            "ROBLOX_STAGING_UNIVERSE_ID": "1",
            "ROBLOX_STAGING_PLACE_ID": "2",
            "ROBLOX_STAGING_PLACE_VERSION": "17",
        }), patch.object(runner, "request", side_effect=fake_request), patch.object(runner.time, "sleep"):
            self.assertEqual(runner.main(), 0)

        self.assertEqual(calls[0], ("POST", "/universes/1/places/2/versions/17/game-servers"))
        self.assertIn(("POST", "/universes/1/places/2/game-servers/job-abc/tasks"), calls)
        self.assertEqual(calls[-1], ("DELETE", "/universes/1/places/2/versions/17/game-servers/job-abc"))

    def test_ai_agent_rejects_workflow_and_test_file_patches(self):
        agent = load_module(ROOT / "scripts/ai_maintenance_agent.py", "ai_maintenance_agent")
        forbidden = [
            ".github/workflows/validate.yml",
            "tests/check_project.py",
            "scripts/roblox_team_test.py",
        ]
        for path in forbidden:
            patch_text = (
                f"diff --git a/{path} b/{path}\n"
                f"--- a/{path}\n+++ b/{path}\n"
                "@@ -1 +1 @@\n-old\n+new\n"
            )
            with self.subTest(path=path):
                with self.assertRaisesRegex(RuntimeError, "forbidden"):
                    agent.validate_and_apply_patch(patch_text)

    def test_ai_agent_redacts_secret_like_values_from_failure_logs(self):
        agent = load_module(ROOT / "scripts/ai_maintenance_agent.py", "ai_maintenance_agent_redaction")
        with tempfile.TemporaryDirectory() as temp_dir:
            log_path = Path(temp_dir) / "failure.log"
            log_path.write_text("api_key=supersecret\nstatus=401\n", encoding="utf-8")
            with patch.dict(os.environ, {"AI_AGENT_FAILURE_LOG": str(log_path)}):
                redacted = agent.load_failure_log()
        self.assertNotIn("supersecret", redacted)
        self.assertIn("[REDACTED]", redacted)

    def test_ai_agent_empty_patch_is_a_noop(self):
        agent = load_module(ROOT / "scripts/ai_maintenance_agent.py", "ai_maintenance_agent_noop")
        self.assertEqual(agent.validate_and_apply_patch(""), [])

    def test_team_test_runner_rejects_partial_configuration(self):
        env = os.environ.copy()
        env.pop("ROBLOX_STAGING_OPEN_CLOUD_API_KEY", None)
        env["ROBLOX_STAGING_UNIVERSE_ID"] = "123"
        env["ROBLOX_STAGING_PLACE_ID"] = "456"
        result = subprocess.run(
            [sys.executable, str(ROOT / "scripts/roblox_team_test.py")],
            env=env,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("ROBLOX_STAGING_OPEN_CLOUD_API_KEY", result.stderr)



    def test_cloudflare_agent_accepts_standard_unified_diff_headers(self):
        agent = load_module(ROOT / "scripts/cloudflare_ai_agent.py", "cloudflare_agent_standard_diff")
        path = "game/src/shared/GameConfig.lua"
        patch_text = (
            f"--- a/{path}\t2026-12-31 00:00:00 +0000\n"
            f"+++ b/{path}\t2026-12-31 00:00:00 +0000\n"
            "@@ -1 +1 @@\n-old\n+new\n"
        )
        self.assertEqual(agent.extract_patch_paths(patch_text), [path])

    def test_cloudflare_agent_accepts_git_diff_headers(self):
        agent = load_module(ROOT / "scripts/cloudflare_ai_agent.py", "cloudflare_agent_git_diff")
        path = "game/src/shared/GameConfig.lua"
        patch_text = (
            f"diff --git a/{path} b/{path}\n"
            f"--- a/{path}\n+++ b/{path}\n"
            "@@ -1 +1 @@\n-old\n+new\n"
        )
        self.assertEqual(agent.extract_patch_paths(patch_text), [path])

    def test_cloudflare_agent_rejects_renames_and_forbidden_paths(self):
        agent = load_module(ROOT / "scripts/cloudflare_ai_agent.py", "cloudflare_agent_rejections")
        cases = [
            ("--- a/game/src/shared/GameConfig.lua\n+++ b/game/src/shared/Other.lua\n@@ -1 +1 @@\n-a\n+b\n", "matching"),
            ("--- a/scripts/cloudflare_ai_agent.py\n+++ b/scripts/cloudflare_ai_agent.py\n@@ -1 +1 @@\n-a\n+b\n", "Forbidden"),
            ("--- a/game/src/shared/GameConfig.lua\n+++ /dev/null\n", "forbidden"),
            ("--- a/game/src/../README.md\n+++ b/game/src/../README.md\n", "Path traversal"),
        ]
        for patch_text, expected in cases:
            with self.subTest(expected=expected):
                with self.assertRaisesRegex(RuntimeError, expected):
                    agent.extract_patch_paths(patch_text)


    def test_cloudflare_agent_context_includes_complete_runtime_sources(self):
        agent = load_module(ROOT / "scripts/cloudflare_ai_agent.py", "cloudflare_agent_full_context")
        supplied = agent.context()
        facility = (ROOT / "game/src/server/Services/FacilityBuilder.lua").read_text(encoding="utf-8")
        client = (ROOT / "game/src/client/RoundClient.client.lua").read_text(encoding="utf-8")
        self.assertIn(facility, supplied)
        self.assertIn(client, supplied)


    def test_cloudflare_agent_retries_once_for_malformed_unified_diff(self):
        agent = load_module(ROOT / "scripts/cloudflare_ai_agent.py", "cloudflare_agent_patch_repair")
        with patch.object(agent, "apply", side_effect=[
            RuntimeError("Malformed unified diff hunk body."),
            ["game/src/client/RoundClient.client.lua"],
        ]) as apply_mock, patch.object(agent, "model", return_value={
            "summary": "Repair malformed patch",
            "patch": "--- a/game/src/client/RoundClient.client.lua\n+++ b/game/src/client/RoundClient.client.lua\n@@ -1 +1 @@\n-a\n+b\n",
        }) as model_mock:
            summary, changed = agent.apply_with_repair("test-token", "original prompt", "initial", "bad diff")
        self.assertEqual(summary, "Repair malformed patch")
        self.assertEqual(changed, ["game/src/client/RoundClient.client.lua"])
        self.assertEqual(apply_mock.call_count, 2)
        self.assertEqual(model_mock.call_count, 1)

    def test_cloudflare_agent_does_not_retry_forbidden_patch(self):
        agent = load_module(ROOT / "scripts/cloudflare_ai_agent.py", "cloudflare_agent_no_unsafe_repair")
        with patch.object(agent, "apply", side_effect=RuntimeError("Forbidden path: .github/workflows/validate.yml")) as apply_mock, patch.object(agent, "model") as model_mock:
            with self.assertRaisesRegex(RuntimeError, "Forbidden path"):
                agent.apply_with_repair("test-token", "prompt", "summary", "bad diff")
        self.assertEqual(apply_mock.call_count, 1)
        model_mock.assert_not_called()


    def test_cloudflare_agent_normalizes_unified_diff_hunk_counts(self):
        agent = load_module(ROOT / "scripts/cloudflare_ai_agent.py", "cloudflare_agent_hunk_normalizer")
        patch_text = (
            "--- a/game/src/client/RoundClient.client.lua\n"
            "+++ b/game/src/client/RoundClient.client.lua\n"
            "@@ -1,99 +1,99 @@\n"
            " context\n"
            "-old\n"
            "+new\n"
        )
        normalized = agent.normalize_unified_diff(patch_text)
        self.assertIn("@@ -1,2 +1,2 @@", normalized)
        self.assertTrue(normalized.endswith("\n"))

    def test_cloudflare_agent_rejects_unified_diff_without_hunks(self):
        agent = load_module(ROOT / "scripts/cloudflare_ai_agent.py", "cloudflare_agent_missing_hunk")
        with self.assertRaisesRegex(RuntimeError, "no valid hunk"):
            agent.normalize_unified_diff(
                "--- a/game/src/client/RoundClient.client.lua\n"
                "+++ b/game/src/client/RoundClient.client.lua\n"
            )


    def test_client_preserves_report_choices_between_timer_updates(self):
        client = (ROOT / "game/src/client/RoundClient.client.lua").read_text(encoding="utf-8")
        self.assertIn("local previousPhase = latestState and latestState.phase", client)
        self.assertIn('state.phase == "Active" and previousPhase ~= "Active"', client)
        self.assertIn("selectedRoom = nil", client)
        self.assertIn("selectedCategory = nil", client)


    def test_cloudflare_agent_scope_validation_reports_actual_paths(self):
        agent = load_module(ROOT / "scripts/cloudflare_ai_agent.py", "cloudflare_agent_scope_diagnostics")
        source = (ROOT / "scripts/cloudflare_ai_agent.py").read_text(encoding="utf-8")
        self.assertIn('detail=f"allowed={allowed!r}; changed={changed!r}; status={status!r}"', source)


    def test_cloudflare_agent_treats_effective_noop_patch_as_no_change(self):
        from types import SimpleNamespace
        agent = load_module(ROOT / "scripts/cloudflare_ai_agent.py", "cloudflare_agent_noop_patch")
        responses = [
            SimpleNamespace(returncode=0, stderr=""),
            SimpleNamespace(returncode=0, stderr=""),
            SimpleNamespace(stdout=""),
        ]
        patch_text = (
            "--- a/game/src/client/RoundClient.client.lua\n"
            "+++ b/game/src/client/RoundClient.client.lua\n"
            "@@ -1 +1 @@\n"
            "-old\n"
            "+new\n"
        )
        with patch.object(agent, "git", side_effect=responses):
            self.assertEqual(agent.apply(patch_text), [])


    def test_cloudflare_agent_treats_unapplicable_repair_as_safe_noop(self):
        agent = load_module(ROOT / "scripts/cloudflare_ai_agent.py", "cloudflare_agent_failed_repair_noop")
        with patch.object(agent, "apply", side_effect=[
            RuntimeError("Patch does not apply cleanly: initial failure"),
            RuntimeError("Patch does not apply cleanly: repaired context mismatch"),
        ]) as apply_mock, patch.object(agent, "model", return_value={
            "summary": "Repair attempted",
            "patch": "--- a/game/src/client/RoundClient.client.lua\n+++ b/game/src/client/RoundClient.client.lua\n@@ -1 +1 @@\n-old\n+new\n",
        }) as model_mock:
            summary, changed = agent.apply_with_repair("test-token", "original prompt", "initial", "bad diff")
        self.assertEqual(summary, "Repair attempted")
        self.assertEqual(changed, [])
        self.assertEqual(apply_mock.call_count, 2)
        self.assertEqual(model_mock.call_count, 1)

if __name__ == "__main__":
    unittest.main()
, catalog, re.MULTILINE)
        self.assertEqual(len(ids), 10)
        self.assertEqual(len(set(ids)), 10)
        for field in ("RoomId", "Category", "PublicHint"):
            self.assertIn(field, catalog)
        for anomaly_id in ids:
            with self.subTest(anomaly=anomaly_id):
                self.assertIn(f'anomalyId == "{anomaly_id}"', builder)

    def test_team_test_smoke_covers_all_ten_anomaly_mutations_and_resets(self):
        smoke = (ROOT / "tests/roblox_team_test_smoke.luau").read_text(encoding="utf-8")
        catalog = (ROOT / "game/src/server/Services/AnomalyCatalog.lua").read_text(encoding="utf-8")
        ids = re.findall(r'^\s+Id = "([a-z_]+)",
    def test_server_validates_reports_without_sending_answer_id(self):
        server = (ROOT / "game/src/server/Services/RoundService.lua").read_text(encoding="utf-8")
        self.assertIn("isAllowedOption", server)
        self.assertIn("GameConfig.ReportCooldownSeconds", server)
        self.assertIn("GameConfig.MaxMistakes", server)
        self.assertIn("payload.roomId == activeAnomaly.RoomId", server)
        self.assertIn("payload.categoryId == activeAnomaly.Category", server)
        self.assertNotIn("anomalyId = activeAnomaly.Id", server)

    def test_client_uses_server_remotes(self):
        client = (ROOT / "game/src/client/RoundClient.client.lua").read_text(encoding="utf-8")
        self.assertIn('WaitForChild("RoundStatus")', client)
        self.assertIn('WaitForChild("SubmitReport")', client)
        self.assertIn("InvokeServer", client)

    def test_round_diagnostics_do_not_expose_the_answer(self):
        server = (ROOT / "game/src/server/Services/RoundService.lua").read_text(encoding="utf-8")
        self.assertIn('SetAttribute("NightShiftPhase", phase)', server)
        self.assertIn('SetAttribute("NightShiftRemainingSeconds", remainingSeconds())', server)
        self.assertNotIn('SetAttribute("NightShiftAnomalyId"', server)

    def test_cloud_smoke_test_checks_real_facility_and_anomaly_props(self):
        smoke = (ROOT / "tests/roblox_team_test_smoke.luau").read_text(encoding="utf-8")
        for expected in ("NightShiftFacility", "WallClock", "OfficeChair", "VisitorBadgeBoard", "NIGHT_SHIFT_TEAM_TEST_SMOKE_OK"):
            self.assertIn(expected, smoke)

    def test_team_test_runner_skips_cleanly_when_unconfigured(self):
        env = os.environ.copy()
        for name in (
            "ROBLOX_STAGING_OPEN_CLOUD_API_KEY",
            "ROBLOX_STAGING_UNIVERSE_ID",
            "ROBLOX_STAGING_PLACE_ID",
        ):
            env.pop(name, None)
        result = subprocess.run(
            [sys.executable, str(ROOT / "scripts/roblox_team_test.py")],
            env=env,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("skipped", result.stdout.lower())

    def test_staging_publisher_is_private_place_scoped_and_polls_operation(self):
        publisher = (ROOT / "scripts/publish_roblox_staging.py").read_text(encoding="utf-8")
        self.assertIn('"assetType": "Place"', publisher)
        self.assertIn('"published": True', publisher)
        self.assertIn("/operations/", publisher)
        self.assertIn("place_version=", publisher)

    def test_staging_publisher_builds_valid_multipart_place_request(self):
        publisher = load_module(ROOT / "scripts/publish_roblox_staging.py", "staging_publisher")
        with tempfile.NamedTemporaryFile() as place_file:
            place_file.write(b"<roblox/>")
            place_file.flush()
            body, content_type = publisher.multipart_place("12345", Path(place_file.name))
        self.assertTrue(content_type.startswith("multipart/form-data; boundary="))
        self.assertIn(b'"assetId": 12345', body)
        self.assertIn(b'"published": true', body)
        self.assertIn(b'filename="RobloxAIStudio.rbxlx"', body)
        self.assertIn(b"<roblox/>", body)

    def test_staging_publisher_polls_and_exports_exact_place_version(self):
        publisher = load_module(ROOT / "scripts/publish_roblox_staging.py", "staging_publisher_main")
        with tempfile.TemporaryDirectory() as temp_dir:
            place_path = Path(temp_dir) / "place.rbxlx"
            output_path = Path(temp_dir) / "github-output.txt"
            place_path.write_bytes(b"<roblox/>")
            fake_responses = [
                {"path": "operations/op-123"},
                {"done": True, "response": {"revisionId": "42", "isPublished": True}},
            ]
            with patch.dict(os.environ, {
                "ROBLOX_STAGING_PUBLISH_API_KEY": "test-key",
                "ROBLOX_STAGING_PLACE_ID": "12345",
                "ROBLOX_STAGING_PLACE_FILE": str(place_path),
                "GITHUB_OUTPUT": str(output_path),
            }), patch.object(publisher, "api_request", side_effect=fake_responses) as api_call, patch.object(publisher.time, "sleep"):
                self.assertEqual(publisher.main(), 0)

            self.assertEqual(api_call.call_count, 2)
            self.assertEqual(api_call.call_args_list[0].args[0], "PATCH")
            self.assertIn("/assets/12345", api_call.call_args_list[0].args[1])
            self.assertEqual(api_call.call_args_list[1].args[0], "GET")
            self.assertIn("/operations/op-123", api_call.call_args_list[1].args[1])
            self.assertEqual(output_path.read_text(encoding="utf-8").strip(), "place_version=42")

    def test_team_test_runner_can_target_exact_published_version(self):
        runner = (ROOT / "scripts/roblox_team_test.py").read_text(encoding="utf-8")
        self.assertIn('versions/{place_version}/game-servers', runner)
        self.assertIn('ROBLOX_STAGING_PLACE_VERSION', runner)

    def test_team_test_runner_uses_exact_version_and_cleans_up_server(self):
        runner = load_module(ROOT / "scripts/roblox_team_test.py", "team_test_runner")
        calls = []

        def fake_request(method, path, api_key, payload=None, retry_registration=False):
            calls.append((method, path))
            if method == "POST" and path.endswith("/versions/17/game-servers"):
                return {"path": "universes/1/places/2/versions/17/game-servers/job-abc"}
            if method == "POST" and path.endswith("/game-servers/job-abc/tasks"):
                return {"path": "universes/1/places/2/game-servers/job-abc/tasks/task-xyz"}
            if method == "GET" and path.endswith("/tasks/task-xyz"):
                return {"state": "COMPLETE", "output": {"results": ["ok"]}}
            if method == "GET" and path.endswith("/tasks/task-xyz/logs"):
                return {"gameServerLogs": [{"message": "NIGHT_SHIFT_TEAM_TEST_SMOKE_OK", "severity": 0}]}
            if method == "DELETE" and path.endswith("/versions/17/game-servers/job-abc"):
                return {}
            raise AssertionError(f"Unexpected API call: {method} {path}")

        with patch.dict(os.environ, {
            "ROBLOX_STAGING_OPEN_CLOUD_API_KEY": "test-key",
            "ROBLOX_STAGING_UNIVERSE_ID": "1",
            "ROBLOX_STAGING_PLACE_ID": "2",
            "ROBLOX_STAGING_PLACE_VERSION": "17",
        }), patch.object(runner, "request", side_effect=fake_request), patch.object(runner.time, "sleep"):
            self.assertEqual(runner.main(), 0)

        self.assertEqual(calls[0], ("POST", "/universes/1/places/2/versions/17/game-servers"))
        self.assertIn(("POST", "/universes/1/places/2/game-servers/job-abc/tasks"), calls)
        self.assertEqual(calls[-1], ("DELETE", "/universes/1/places/2/versions/17/game-servers/job-abc"))

    def test_ai_agent_rejects_workflow_and_test_file_patches(self):
        agent = load_module(ROOT / "scripts/ai_maintenance_agent.py", "ai_maintenance_agent")
        forbidden = [
            ".github/workflows/validate.yml",
            "tests/check_project.py",
            "scripts/roblox_team_test.py",
        ]
        for path in forbidden:
            patch_text = (
                f"diff --git a/{path} b/{path}\n"
                f"--- a/{path}\n+++ b/{path}\n"
                "@@ -1 +1 @@\n-old\n+new\n"
            )
            with self.subTest(path=path):
                with self.assertRaisesRegex(RuntimeError, "forbidden"):
                    agent.validate_and_apply_patch(patch_text)

    def test_ai_agent_redacts_secret_like_values_from_failure_logs(self):
        agent = load_module(ROOT / "scripts/ai_maintenance_agent.py", "ai_maintenance_agent_redaction")
        with tempfile.TemporaryDirectory() as temp_dir:
            log_path = Path(temp_dir) / "failure.log"
            log_path.write_text("api_key=supersecret\nstatus=401\n", encoding="utf-8")
            with patch.dict(os.environ, {"AI_AGENT_FAILURE_LOG": str(log_path)}):
                redacted = agent.load_failure_log()
        self.assertNotIn("supersecret", redacted)
        self.assertIn("[REDACTED]", redacted)

    def test_ai_agent_empty_patch_is_a_noop(self):
        agent = load_module(ROOT / "scripts/ai_maintenance_agent.py", "ai_maintenance_agent_noop")
        self.assertEqual(agent.validate_and_apply_patch(""), [])

    def test_team_test_runner_rejects_partial_configuration(self):
        env = os.environ.copy()
        env.pop("ROBLOX_STAGING_OPEN_CLOUD_API_KEY", None)
        env["ROBLOX_STAGING_UNIVERSE_ID"] = "123"
        env["ROBLOX_STAGING_PLACE_ID"] = "456"
        result = subprocess.run(
            [sys.executable, str(ROOT / "scripts/roblox_team_test.py")],
            env=env,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("ROBLOX_STAGING_OPEN_CLOUD_API_KEY", result.stderr)



    def test_cloudflare_agent_accepts_standard_unified_diff_headers(self):
        agent = load_module(ROOT / "scripts/cloudflare_ai_agent.py", "cloudflare_agent_standard_diff")
        path = "game/src/shared/GameConfig.lua"
        patch_text = (
            f"--- a/{path}\t2026-12-31 00:00:00 +0000\n"
            f"+++ b/{path}\t2026-12-31 00:00:00 +0000\n"
            "@@ -1 +1 @@\n-old\n+new\n"
        )
        self.assertEqual(agent.extract_patch_paths(patch_text), [path])

    def test_cloudflare_agent_accepts_git_diff_headers(self):
        agent = load_module(ROOT / "scripts/cloudflare_ai_agent.py", "cloudflare_agent_git_diff")
        path = "game/src/shared/GameConfig.lua"
        patch_text = (
            f"diff --git a/{path} b/{path}\n"
            f"--- a/{path}\n+++ b/{path}\n"
            "@@ -1 +1 @@\n-old\n+new\n"
        )
        self.assertEqual(agent.extract_patch_paths(patch_text), [path])

    def test_cloudflare_agent_rejects_renames_and_forbidden_paths(self):
        agent = load_module(ROOT / "scripts/cloudflare_ai_agent.py", "cloudflare_agent_rejections")
        cases = [
            ("--- a/game/src/shared/GameConfig.lua\n+++ b/game/src/shared/Other.lua\n@@ -1 +1 @@\n-a\n+b\n", "matching"),
            ("--- a/scripts/cloudflare_ai_agent.py\n+++ b/scripts/cloudflare_ai_agent.py\n@@ -1 +1 @@\n-a\n+b\n", "Forbidden"),
            ("--- a/game/src/shared/GameConfig.lua\n+++ /dev/null\n", "forbidden"),
            ("--- a/game/src/../README.md\n+++ b/game/src/../README.md\n", "Path traversal"),
        ]
        for patch_text, expected in cases:
            with self.subTest(expected=expected):
                with self.assertRaisesRegex(RuntimeError, expected):
                    agent.extract_patch_paths(patch_text)


    def test_cloudflare_agent_context_includes_complete_runtime_sources(self):
        agent = load_module(ROOT / "scripts/cloudflare_ai_agent.py", "cloudflare_agent_full_context")
        supplied = agent.context()
        facility = (ROOT / "game/src/server/Services/FacilityBuilder.lua").read_text(encoding="utf-8")
        client = (ROOT / "game/src/client/RoundClient.client.lua").read_text(encoding="utf-8")
        self.assertIn(facility, supplied)
        self.assertIn(client, supplied)


    def test_cloudflare_agent_retries_once_for_malformed_unified_diff(self):
        agent = load_module(ROOT / "scripts/cloudflare_ai_agent.py", "cloudflare_agent_patch_repair")
        with patch.object(agent, "apply", side_effect=[
            RuntimeError("Malformed unified diff hunk body."),
            ["game/src/client/RoundClient.client.lua"],
        ]) as apply_mock, patch.object(agent, "model", return_value={
            "summary": "Repair malformed patch",
            "patch": "--- a/game/src/client/RoundClient.client.lua\n+++ b/game/src/client/RoundClient.client.lua\n@@ -1 +1 @@\n-a\n+b\n",
        }) as model_mock:
            summary, changed = agent.apply_with_repair("test-token", "original prompt", "initial", "bad diff")
        self.assertEqual(summary, "Repair malformed patch")
        self.assertEqual(changed, ["game/src/client/RoundClient.client.lua"])
        self.assertEqual(apply_mock.call_count, 2)
        self.assertEqual(model_mock.call_count, 1)

    def test_cloudflare_agent_does_not_retry_forbidden_patch(self):
        agent = load_module(ROOT / "scripts/cloudflare_ai_agent.py", "cloudflare_agent_no_unsafe_repair")
        with patch.object(agent, "apply", side_effect=RuntimeError("Forbidden path: .github/workflows/validate.yml")) as apply_mock, patch.object(agent, "model") as model_mock:
            with self.assertRaisesRegex(RuntimeError, "Forbidden path"):
                agent.apply_with_repair("test-token", "prompt", "summary", "bad diff")
        self.assertEqual(apply_mock.call_count, 1)
        model_mock.assert_not_called()


    def test_cloudflare_agent_normalizes_unified_diff_hunk_counts(self):
        agent = load_module(ROOT / "scripts/cloudflare_ai_agent.py", "cloudflare_agent_hunk_normalizer")
        patch_text = (
            "--- a/game/src/client/RoundClient.client.lua\n"
            "+++ b/game/src/client/RoundClient.client.lua\n"
            "@@ -1,99 +1,99 @@\n"
            " context\n"
            "-old\n"
            "+new\n"
        )
        normalized = agent.normalize_unified_diff(patch_text)
        self.assertIn("@@ -1,2 +1,2 @@", normalized)
        self.assertTrue(normalized.endswith("\n"))

    def test_cloudflare_agent_rejects_unified_diff_without_hunks(self):
        agent = load_module(ROOT / "scripts/cloudflare_ai_agent.py", "cloudflare_agent_missing_hunk")
        with self.assertRaisesRegex(RuntimeError, "no valid hunk"):
            agent.normalize_unified_diff(
                "--- a/game/src/client/RoundClient.client.lua\n"
                "+++ b/game/src/client/RoundClient.client.lua\n"
            )


    def test_client_preserves_report_choices_between_timer_updates(self):
        client = (ROOT / "game/src/client/RoundClient.client.lua").read_text(encoding="utf-8")
        self.assertIn("local previousPhase = latestState and latestState.phase", client)
        self.assertIn('state.phase == "Active" and previousPhase ~= "Active"', client)
        self.assertIn("selectedRoom = nil", client)
        self.assertIn("selectedCategory = nil", client)


    def test_cloudflare_agent_scope_validation_reports_actual_paths(self):
        agent = load_module(ROOT / "scripts/cloudflare_ai_agent.py", "cloudflare_agent_scope_diagnostics")
        source = (ROOT / "scripts/cloudflare_ai_agent.py").read_text(encoding="utf-8")
        self.assertIn('detail=f"allowed={allowed!r}; changed={changed!r}; status={status!r}"', source)


    def test_cloudflare_agent_treats_effective_noop_patch_as_no_change(self):
        from types import SimpleNamespace
        agent = load_module(ROOT / "scripts/cloudflare_ai_agent.py", "cloudflare_agent_noop_patch")
        responses = [
            SimpleNamespace(returncode=0, stderr=""),
            SimpleNamespace(returncode=0, stderr=""),
            SimpleNamespace(stdout=""),
        ]
        patch_text = (
            "--- a/game/src/client/RoundClient.client.lua\n"
            "+++ b/game/src/client/RoundClient.client.lua\n"
            "@@ -1 +1 @@\n"
            "-old\n"
            "+new\n"
        )
        with patch.object(agent, "git", side_effect=responses):
            self.assertEqual(agent.apply(patch_text), [])


    def test_cloudflare_agent_treats_unapplicable_repair_as_safe_noop(self):
        agent = load_module(ROOT / "scripts/cloudflare_ai_agent.py", "cloudflare_agent_failed_repair_noop")
        with patch.object(agent, "apply", side_effect=[
            RuntimeError("Patch does not apply cleanly: initial failure"),
            RuntimeError("Patch does not apply cleanly: repaired context mismatch"),
        ]) as apply_mock, patch.object(agent, "model", return_value={
            "summary": "Repair attempted",
            "patch": "--- a/game/src/client/RoundClient.client.lua\n+++ b/game/src/client/RoundClient.client.lua\n@@ -1 +1 @@\n-old\n+new\n",
        }) as model_mock:
            summary, changed = agent.apply_with_repair("test-token", "original prompt", "initial", "bad diff")
        self.assertEqual(summary, "Repair attempted")
        self.assertEqual(changed, [])
        self.assertEqual(apply_mock.call_count, 2)
        self.assertEqual(model_mock.call_count, 1)

if __name__ == "__main__":
    unittest.main()
, catalog, re.MULTILINE)
        for anomaly_id in ids:
            with self.subTest(anomaly=anomaly_id):
                self.assertIn(f'ApplyAnomaly("{anomaly_id}")', smoke)
        self.assertGreaterEqual(smoke.count('reset()'), 10)

    def test_server_validates_reports_without_sending_answer_id(self):
        server = (ROOT / "game/src/server/Services/RoundService.lua").read_text(encoding="utf-8")
        self.assertIn("isAllowedOption", server)
        self.assertIn("GameConfig.ReportCooldownSeconds", server)
        self.assertIn("GameConfig.MaxMistakes", server)
        self.assertIn("payload.roomId == activeAnomaly.RoomId", server)
        self.assertIn("payload.categoryId == activeAnomaly.Category", server)
        self.assertNotIn("anomalyId = activeAnomaly.Id", server)

    def test_client_uses_server_remotes(self):
        client = (ROOT / "game/src/client/RoundClient.client.lua").read_text(encoding="utf-8")
        self.assertIn('WaitForChild("RoundStatus")', client)
        self.assertIn('WaitForChild("SubmitReport")', client)
        self.assertIn("InvokeServer", client)

    def test_round_diagnostics_do_not_expose_the_answer(self):
        server = (ROOT / "game/src/server/Services/RoundService.lua").read_text(encoding="utf-8")
        self.assertIn('SetAttribute("NightShiftPhase", phase)', server)
        self.assertIn('SetAttribute("NightShiftRemainingSeconds", remainingSeconds())', server)
        self.assertNotIn('SetAttribute("NightShiftAnomalyId"', server)

    def test_cloud_smoke_test_checks_real_facility_and_anomaly_props(self):
        smoke = (ROOT / "tests/roblox_team_test_smoke.luau").read_text(encoding="utf-8")
        for expected in ("NightShiftFacility", "WallClock", "OfficeChair", "VisitorBadgeBoard", "NIGHT_SHIFT_TEAM_TEST_SMOKE_OK"):
            self.assertIn(expected, smoke)

    def test_team_test_runner_skips_cleanly_when_unconfigured(self):
        env = os.environ.copy()
        for name in (
            "ROBLOX_STAGING_OPEN_CLOUD_API_KEY",
            "ROBLOX_STAGING_UNIVERSE_ID",
            "ROBLOX_STAGING_PLACE_ID",
        ):
            env.pop(name, None)
        result = subprocess.run(
            [sys.executable, str(ROOT / "scripts/roblox_team_test.py")],
            env=env,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("skipped", result.stdout.lower())

    def test_staging_publisher_is_private_place_scoped_and_polls_operation(self):
        publisher = (ROOT / "scripts/publish_roblox_staging.py").read_text(encoding="utf-8")
        self.assertIn('"assetType": "Place"', publisher)
        self.assertIn('"published": True', publisher)
        self.assertIn("/operations/", publisher)
        self.assertIn("place_version=", publisher)

    def test_staging_publisher_builds_valid_multipart_place_request(self):
        publisher = load_module(ROOT / "scripts/publish_roblox_staging.py", "staging_publisher")
        with tempfile.NamedTemporaryFile() as place_file:
            place_file.write(b"<roblox/>")
            place_file.flush()
            body, content_type = publisher.multipart_place("12345", Path(place_file.name))
        self.assertTrue(content_type.startswith("multipart/form-data; boundary="))
        self.assertIn(b'"assetId": 12345', body)
        self.assertIn(b'"published": true', body)
        self.assertIn(b'filename="RobloxAIStudio.rbxlx"', body)
        self.assertIn(b"<roblox/>", body)

    def test_staging_publisher_polls_and_exports_exact_place_version(self):
        publisher = load_module(ROOT / "scripts/publish_roblox_staging.py", "staging_publisher_main")
        with tempfile.TemporaryDirectory() as temp_dir:
            place_path = Path(temp_dir) / "place.rbxlx"
            output_path = Path(temp_dir) / "github-output.txt"
            place_path.write_bytes(b"<roblox/>")
            fake_responses = [
                {"path": "operations/op-123"},
                {"done": True, "response": {"revisionId": "42", "isPublished": True}},
            ]
            with patch.dict(os.environ, {
                "ROBLOX_STAGING_PUBLISH_API_KEY": "test-key",
                "ROBLOX_STAGING_PLACE_ID": "12345",
                "ROBLOX_STAGING_PLACE_FILE": str(place_path),
                "GITHUB_OUTPUT": str(output_path),
            }), patch.object(publisher, "api_request", side_effect=fake_responses) as api_call, patch.object(publisher.time, "sleep"):
                self.assertEqual(publisher.main(), 0)

            self.assertEqual(api_call.call_count, 2)
            self.assertEqual(api_call.call_args_list[0].args[0], "PATCH")
            self.assertIn("/assets/12345", api_call.call_args_list[0].args[1])
            self.assertEqual(api_call.call_args_list[1].args[0], "GET")
            self.assertIn("/operations/op-123", api_call.call_args_list[1].args[1])
            self.assertEqual(output_path.read_text(encoding="utf-8").strip(), "place_version=42")

    def test_team_test_runner_can_target_exact_published_version(self):
        runner = (ROOT / "scripts/roblox_team_test.py").read_text(encoding="utf-8")
        self.assertIn('versions/{place_version}/game-servers', runner)
        self.assertIn('ROBLOX_STAGING_PLACE_VERSION', runner)

    def test_team_test_runner_uses_exact_version_and_cleans_up_server(self):
        runner = load_module(ROOT / "scripts/roblox_team_test.py", "team_test_runner")
        calls = []

        def fake_request(method, path, api_key, payload=None, retry_registration=False):
            calls.append((method, path))
            if method == "POST" and path.endswith("/versions/17/game-servers"):
                return {"path": "universes/1/places/2/versions/17/game-servers/job-abc"}
            if method == "POST" and path.endswith("/game-servers/job-abc/tasks"):
                return {"path": "universes/1/places/2/game-servers/job-abc/tasks/task-xyz"}
            if method == "GET" and path.endswith("/tasks/task-xyz"):
                return {"state": "COMPLETE", "output": {"results": ["ok"]}}
            if method == "GET" and path.endswith("/tasks/task-xyz/logs"):
                return {"gameServerLogs": [{"message": "NIGHT_SHIFT_TEAM_TEST_SMOKE_OK", "severity": 0}]}
            if method == "DELETE" and path.endswith("/versions/17/game-servers/job-abc"):
                return {}
            raise AssertionError(f"Unexpected API call: {method} {path}")

        with patch.dict(os.environ, {
            "ROBLOX_STAGING_OPEN_CLOUD_API_KEY": "test-key",
            "ROBLOX_STAGING_UNIVERSE_ID": "1",
            "ROBLOX_STAGING_PLACE_ID": "2",
            "ROBLOX_STAGING_PLACE_VERSION": "17",
        }), patch.object(runner, "request", side_effect=fake_request), patch.object(runner.time, "sleep"):
            self.assertEqual(runner.main(), 0)

        self.assertEqual(calls[0], ("POST", "/universes/1/places/2/versions/17/game-servers"))
        self.assertIn(("POST", "/universes/1/places/2/game-servers/job-abc/tasks"), calls)
        self.assertEqual(calls[-1], ("DELETE", "/universes/1/places/2/versions/17/game-servers/job-abc"))

    def test_ai_agent_rejects_workflow_and_test_file_patches(self):
        agent = load_module(ROOT / "scripts/ai_maintenance_agent.py", "ai_maintenance_agent")
        forbidden = [
            ".github/workflows/validate.yml",
            "tests/check_project.py",
            "scripts/roblox_team_test.py",
        ]
        for path in forbidden:
            patch_text = (
                f"diff --git a/{path} b/{path}\n"
                f"--- a/{path}\n+++ b/{path}\n"
                "@@ -1 +1 @@\n-old\n+new\n"
            )
            with self.subTest(path=path):
                with self.assertRaisesRegex(RuntimeError, "forbidden"):
                    agent.validate_and_apply_patch(patch_text)

    def test_ai_agent_redacts_secret_like_values_from_failure_logs(self):
        agent = load_module(ROOT / "scripts/ai_maintenance_agent.py", "ai_maintenance_agent_redaction")
        with tempfile.TemporaryDirectory() as temp_dir:
            log_path = Path(temp_dir) / "failure.log"
            log_path.write_text("api_key=supersecret\nstatus=401\n", encoding="utf-8")
            with patch.dict(os.environ, {"AI_AGENT_FAILURE_LOG": str(log_path)}):
                redacted = agent.load_failure_log()
        self.assertNotIn("supersecret", redacted)
        self.assertIn("[REDACTED]", redacted)

    def test_ai_agent_empty_patch_is_a_noop(self):
        agent = load_module(ROOT / "scripts/ai_maintenance_agent.py", "ai_maintenance_agent_noop")
        self.assertEqual(agent.validate_and_apply_patch(""), [])

    def test_team_test_runner_rejects_partial_configuration(self):
        env = os.environ.copy()
        env.pop("ROBLOX_STAGING_OPEN_CLOUD_API_KEY", None)
        env["ROBLOX_STAGING_UNIVERSE_ID"] = "123"
        env["ROBLOX_STAGING_PLACE_ID"] = "456"
        result = subprocess.run(
            [sys.executable, str(ROOT / "scripts/roblox_team_test.py")],
            env=env,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("ROBLOX_STAGING_OPEN_CLOUD_API_KEY", result.stderr)



    def test_cloudflare_agent_accepts_standard_unified_diff_headers(self):
        agent = load_module(ROOT / "scripts/cloudflare_ai_agent.py", "cloudflare_agent_standard_diff")
        path = "game/src/shared/GameConfig.lua"
        patch_text = (
            f"--- a/{path}\t2026-12-31 00:00:00 +0000\n"
            f"+++ b/{path}\t2026-12-31 00:00:00 +0000\n"
            "@@ -1 +1 @@\n-old\n+new\n"
        )
        self.assertEqual(agent.extract_patch_paths(patch_text), [path])

    def test_cloudflare_agent_accepts_git_diff_headers(self):
        agent = load_module(ROOT / "scripts/cloudflare_ai_agent.py", "cloudflare_agent_git_diff")
        path = "game/src/shared/GameConfig.lua"
        patch_text = (
            f"diff --git a/{path} b/{path}\n"
            f"--- a/{path}\n+++ b/{path}\n"
            "@@ -1 +1 @@\n-old\n+new\n"
        )
        self.assertEqual(agent.extract_patch_paths(patch_text), [path])

    def test_cloudflare_agent_rejects_renames_and_forbidden_paths(self):
        agent = load_module(ROOT / "scripts/cloudflare_ai_agent.py", "cloudflare_agent_rejections")
        cases = [
            ("--- a/game/src/shared/GameConfig.lua\n+++ b/game/src/shared/Other.lua\n@@ -1 +1 @@\n-a\n+b\n", "matching"),
            ("--- a/scripts/cloudflare_ai_agent.py\n+++ b/scripts/cloudflare_ai_agent.py\n@@ -1 +1 @@\n-a\n+b\n", "Forbidden"),
            ("--- a/game/src/shared/GameConfig.lua\n+++ /dev/null\n", "forbidden"),
            ("--- a/game/src/../README.md\n+++ b/game/src/../README.md\n", "Path traversal"),
        ]
        for patch_text, expected in cases:
            with self.subTest(expected=expected):
                with self.assertRaisesRegex(RuntimeError, expected):
                    agent.extract_patch_paths(patch_text)


    def test_cloudflare_agent_context_includes_complete_runtime_sources(self):
        agent = load_module(ROOT / "scripts/cloudflare_ai_agent.py", "cloudflare_agent_full_context")
        supplied = agent.context()
        facility = (ROOT / "game/src/server/Services/FacilityBuilder.lua").read_text(encoding="utf-8")
        client = (ROOT / "game/src/client/RoundClient.client.lua").read_text(encoding="utf-8")
        self.assertIn(facility, supplied)
        self.assertIn(client, supplied)


    def test_cloudflare_agent_retries_once_for_malformed_unified_diff(self):
        agent = load_module(ROOT / "scripts/cloudflare_ai_agent.py", "cloudflare_agent_patch_repair")
        with patch.object(agent, "apply", side_effect=[
            RuntimeError("Malformed unified diff hunk body."),
            ["game/src/client/RoundClient.client.lua"],
        ]) as apply_mock, patch.object(agent, "model", return_value={
            "summary": "Repair malformed patch",
            "patch": "--- a/game/src/client/RoundClient.client.lua\n+++ b/game/src/client/RoundClient.client.lua\n@@ -1 +1 @@\n-a\n+b\n",
        }) as model_mock:
            summary, changed = agent.apply_with_repair("test-token", "original prompt", "initial", "bad diff")
        self.assertEqual(summary, "Repair malformed patch")
        self.assertEqual(changed, ["game/src/client/RoundClient.client.lua"])
        self.assertEqual(apply_mock.call_count, 2)
        self.assertEqual(model_mock.call_count, 1)

    def test_cloudflare_agent_does_not_retry_forbidden_patch(self):
        agent = load_module(ROOT / "scripts/cloudflare_ai_agent.py", "cloudflare_agent_no_unsafe_repair")
        with patch.object(agent, "apply", side_effect=RuntimeError("Forbidden path: .github/workflows/validate.yml")) as apply_mock, patch.object(agent, "model") as model_mock:
            with self.assertRaisesRegex(RuntimeError, "Forbidden path"):
                agent.apply_with_repair("test-token", "prompt", "summary", "bad diff")
        self.assertEqual(apply_mock.call_count, 1)
        model_mock.assert_not_called()


    def test_cloudflare_agent_normalizes_unified_diff_hunk_counts(self):
        agent = load_module(ROOT / "scripts/cloudflare_ai_agent.py", "cloudflare_agent_hunk_normalizer")
        patch_text = (
            "--- a/game/src/client/RoundClient.client.lua\n"
            "+++ b/game/src/client/RoundClient.client.lua\n"
            "@@ -1,99 +1,99 @@\n"
            " context\n"
            "-old\n"
            "+new\n"
        )
        normalized = agent.normalize_unified_diff(patch_text)
        self.assertIn("@@ -1,2 +1,2 @@", normalized)
        self.assertTrue(normalized.endswith("\n"))

    def test_cloudflare_agent_rejects_unified_diff_without_hunks(self):
        agent = load_module(ROOT / "scripts/cloudflare_ai_agent.py", "cloudflare_agent_missing_hunk")
        with self.assertRaisesRegex(RuntimeError, "no valid hunk"):
            agent.normalize_unified_diff(
                "--- a/game/src/client/RoundClient.client.lua\n"
                "+++ b/game/src/client/RoundClient.client.lua\n"
            )


    def test_client_preserves_report_choices_between_timer_updates(self):
        client = (ROOT / "game/src/client/RoundClient.client.lua").read_text(encoding="utf-8")
        self.assertIn("local previousPhase = latestState and latestState.phase", client)
        self.assertIn('state.phase == "Active" and previousPhase ~= "Active"', client)
        self.assertIn("selectedRoom = nil", client)
        self.assertIn("selectedCategory = nil", client)


    def test_cloudflare_agent_scope_validation_reports_actual_paths(self):
        agent = load_module(ROOT / "scripts/cloudflare_ai_agent.py", "cloudflare_agent_scope_diagnostics")
        source = (ROOT / "scripts/cloudflare_ai_agent.py").read_text(encoding="utf-8")
        self.assertIn('detail=f"allowed={allowed!r}; changed={changed!r}; status={status!r}"', source)


    def test_cloudflare_agent_treats_effective_noop_patch_as_no_change(self):
        from types import SimpleNamespace
        agent = load_module(ROOT / "scripts/cloudflare_ai_agent.py", "cloudflare_agent_noop_patch")
        responses = [
            SimpleNamespace(returncode=0, stderr=""),
            SimpleNamespace(returncode=0, stderr=""),
            SimpleNamespace(stdout=""),
        ]
        patch_text = (
            "--- a/game/src/client/RoundClient.client.lua\n"
            "+++ b/game/src/client/RoundClient.client.lua\n"
            "@@ -1 +1 @@\n"
            "-old\n"
            "+new\n"
        )
        with patch.object(agent, "git", side_effect=responses):
            self.assertEqual(agent.apply(patch_text), [])


    def test_cloudflare_agent_treats_unapplicable_repair_as_safe_noop(self):
        agent = load_module(ROOT / "scripts/cloudflare_ai_agent.py", "cloudflare_agent_failed_repair_noop")
        with patch.object(agent, "apply", side_effect=[
            RuntimeError("Patch does not apply cleanly: initial failure"),
            RuntimeError("Patch does not apply cleanly: repaired context mismatch"),
        ]) as apply_mock, patch.object(agent, "model", return_value={
            "summary": "Repair attempted",
            "patch": "--- a/game/src/client/RoundClient.client.lua\n+++ b/game/src/client/RoundClient.client.lua\n@@ -1 +1 @@\n-old\n+new\n",
        }) as model_mock:
            summary, changed = agent.apply_with_repair("test-token", "original prompt", "initial", "bad diff")
        self.assertEqual(summary, "Repair attempted")
        self.assertEqual(changed, [])
        self.assertEqual(apply_mock.call_count, 2)
        self.assertEqual(model_mock.call_count, 1)

if __name__ == "__main__":
    unittest.main()
