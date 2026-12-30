import json
import re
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
        ]
        for path in required:
            with self.subTest(path=str(path)):
                self.assertTrue(path.is_file())

    def test_anomaly_catalog_has_three_server_side_scenarios(self):
        catalog = (ROOT / "game/src/server/Services/AnomalyCatalog.lua").read_text(encoding="utf-8")
        self.assertEqual(len(re.findall(r'^\\s+Id = "([a-z_]+)"), 3)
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


if __name__ == "__main__":
    unittest.main()
, catalog, re.MULTILINE)), 3)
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


if __name__ == "__main__":
    unittest.main()
