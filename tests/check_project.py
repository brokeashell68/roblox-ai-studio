import json
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class ProjectScaffoldTests(unittest.TestCase):
    def test_rojo_project_is_valid_json(self):
        project = json.loads((ROOT / "default.project.json").read_text(encoding="utf-8"))
        self.assertEqual(project["name"], "RobloxAIStudio")
        self.assertIn("tree", project)

    def test_required_lua_files_exist(self):
        required = [
            ROOT / "game/src/shared/GameConfig.lua",
            ROOT / "game/src/server/Bootstrap.server.lua",
        ]
        for path in required:
            with self.subTest(path=str(path)):
                self.assertTrue(path.is_file())


if __name__ == "__main__":
    unittest.main()
