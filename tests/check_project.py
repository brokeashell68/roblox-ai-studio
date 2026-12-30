import json
import os
import re
import subprocess
import sys
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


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
        ]
        for path in required:
            with self.subTest(path=str(path)):
                self.assertTrue(path.is_file())

    def test_anomaly_catalog_has_three_server_side_scenarios(self):
        catalog = (ROOT / "game/src/server/Services/AnomalyCatalog.lua").read_text(encoding="utf-8")
        ids = re.findall(r'^\s+Id = "([a-z_]+)",$', catalog, re.MULTILINE)
        self.assertEqual(len(ids), 3)
        self.assertEqual(len(set(ids)), 3)
        for field in ("RoomId", "Category", "PublicHint"):
            self.assertIn(field, catalog)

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

    def test_team_test_runner_can_target_exact_published_version(self):
        runner = (ROOT / "scripts/roblox_team_test.py").read_text(encoding="utf-8")
        self.assertIn('versions/{place_version}/game-servers', runner)
        self.assertIn('ROBLOX_STAGING_PLACE_VERSION', runner)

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


if __name__ == "__main__":
    unittest.main()
