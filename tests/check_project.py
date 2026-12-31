import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class ExpeditionProjectTests(unittest.TestCase):
    def test_rojo_project_maps_runtime_services(self):
        project = json.loads((ROOT / "default.project.json").read_text(encoding="utf-8"))
        self.assertEqual(project["name"], "ExpeditionRecovery")
        tree = project["tree"]
        self.assertEqual(tree["ReplicatedStorage"]["Shared"]["$path"], "game/src/shared")
        self.assertEqual(tree["ServerScriptService"]["Server"]["$path"], "game/src/server")
        self.assertEqual(tree["StarterPlayer"]["StarterPlayerScripts"]["$path"], "game/src/client")

    def test_expedition_runtime_files_exist(self):
        required = [
            "game/src/shared/GameConfig.lua",
            "game/src/server/Bootstrap.server.lua",
            "game/src/server/Services/WorldBuilder.lua",
            "game/src/server/Services/ExpeditionService.lua",
            "game/src/client/ExpeditionClient.client.lua",
            "tests/roblox_team_test_smoke.luau",
            "scripts/roblox_team_test.py",
            "scripts/publish_roblox_staging.py",
        ]
        for relative in required:
            with self.subTest(path=relative):
                self.assertTrue((ROOT / relative).is_file())

    def test_anomaly_game_runtime_is_removed(self):
        retired = [
            "game/src/server/Services/AnomalyCatalog.lua",
            "game/src/server/Services/FacilityBuilder.lua",
            "game/src/server/Services/RoundService.lua",
            "game/src/client/RoundClient.client.lua",
        ]
        for relative in retired:
            with self.subTest(path=relative):
                self.assertFalse((ROOT / relative).exists())

    def test_departure_waits_for_every_player_to_be_seated_and_ready(self):
        source = (ROOT / "game/src/server/Services/ExpeditionService.lua").read_text(encoding="utf-8")
        self.assertIn("local function allReady()", source)
        self.assertIn("not seated(player)", source)
        self.assertIn("readyByUserId[player.UserId] ~= true", source)
        self.assertIn("if allReady() then depart() end", source)

    def test_objective_and_extraction_are_server_owned(self):
        source = (ROOT / "game/src/server/Services/ExpeditionService.lua").read_text(encoding="utf-8")
        for required in ("ChooseContract", "SetReady", "relayPrompt", "extractionPrompt", "objectiveComplete", "Returning"):
            self.assertIn(required, source)

    def test_contract_board_closes_when_departure_begins(self):
        source = (ROOT / "game/src/client/ExpeditionClient.client.lua").read_text(encoding="utf-8")
        departing = source.split('elseif state.phase == "Departing" then', 1)[1]
        departing = departing.split('elseif state.phase == "Arrival" then', 1)[0]
        self.assertIn("boardOpen = false", departing)

    def test_departure_rechecks_readiness_when_a_player_leaves(self):
        source = (ROOT / "game/src/server/Services/ExpeditionService.lua").read_text(encoding="utf-8")
        removing = source.split("Players.PlayerRemoving:Connect(function(player)", 1)[1]
        removing = removing.split("\n    end)", 1)[0]
        self.assertIn("task.defer(function()", removing)
        self.assertIn("if allReady() then depart() end", removing)

    def test_contract_can_be_selected_before_boarding_the_pod(self):
        source = (ROOT / "game/src/client/ExpeditionClient.client.lua").read_text(encoding="utf-8")
        self.assertIn("contractButton.Visible = boardOpen and not state.localReady", source)
        self.assertIn("local boardOpen = false", source)
        self.assertNotIn("contractButton.Visible = boardOpen and state.localSeated", source)

    def test_proximity_interactions_are_server_validated(self):
        source = (ROOT / "game/src/server/Services/ExpeditionService.lua").read_text(encoding="utf-8")
        self.assertIn("local function nearPrompt(player, prompt)", source)
        self.assertIn("prompt.MaxActivationDistance + 2", source)
        self.assertIn("humanoid.Health <= 0", source)
        self.assertIn("nearPrompt(player, seatPrompt)", source)
        self.assertIn("nearPrompt(player, world.headquarters.boardPrompt)", source)
        self.assertIn("nearPrompt(player, world.expedition.relayPrompt)", source)
        self.assertIn("nearPrompt(player, world.expedition.extractionPrompt)", source)
        self.assertIn("boardOpenedByUserId[player.UserId]", source)
        self.assertIn("OpenContractBoardFirst", source)

    def test_transport_has_short_fade_and_arrival_sequence(self):
        config = (ROOT / "game/src/shared/GameConfig.lua").read_text(encoding="utf-8")
        service = (ROOT / "game/src/server/Services/ExpeditionService.lua").read_text(encoding="utf-8")
        client = (ROOT / "game/src/client/ExpeditionClient.client.lua").read_text(encoding="utf-8")
        self.assertIn("DepartureFadeSeconds = 1.25", config)
        self.assertIn("ArrivalSequenceSeconds = 1.6", config)
        self.assertIn('state.phase == "Arrival"', client)
        self.assertIn("TweenService", service)

    def test_world_has_hq_pod_and_sunken_station(self):
        source = (ROOT / "game/src/server/Services/WorldBuilder.lua").read_text(encoding="utf-8")
        for required in ("Headquarters", "DeparturePod", "ArrivalPod", "SunkenStation", "RelayGeneratorBase", "ExtractionBeacon"):
            self.assertIn(required, source)

    def test_world_has_practical_hq_and_station_lighting(self):
        source = (ROOT / "game/src/server/Services/WorldBuilder.lua").read_text(encoding="utf-8")
        for required in ("HQOverheadLamp", "AmberWallSconce", "EmergencyBulkheadLamp"):
            self.assertIn(required, source)
        self.assertIn("light(lamp, C.cyan, 1.5, 38)", source)
        self.assertIn("Lighting.ClockTime, Lighting.Brightness = 18.3, 2.5", source)

    def test_world_has_architectural_detail_and_navigation_markings(self):
        source = (ROOT / "game/src/server/Services/WorldBuilder.lua").read_text(encoding="utf-8")
        for required in (
            "CeilingShell", "StructuralColumn", "OperationsConsole", "DispatchConsole",
            "DockLaneMark", "BulkheadRib", "RelayStatusConsole", "FloodControlConsole",
            "CorridorGuideMark", "HazardBoundaryMark",
        ):
            self.assertIn(required, source)
        self.assertIn("local function wallConsole", source)
        self.assertIn("local function floorMark", source)

    def test_transport_and_relay_have_distinctive_hero_prop_details(self):
        source = (ROOT / "game/src/server/Services/WorldBuilder.lua").read_text(encoding="utf-8")
        for required in (
            "RearThruster", "ThrusterGlow", "HullServiceStrip", "LowerKeel",
            "RelayAssembly", "RelaySupport", "ContainmentRail", "RelayCore",
        ):
            self.assertIn(required, source)
        self.assertIn("CFrame.Angles(0, 0, math.rad(90))", source)
        self.assertIn('relay.Shape = Enum.PartType.Cylinder', source)

    def test_relay_core_and_prompt_remain_direct_station_children(self):
        world = (ROOT / "game/src/server/Services/WorldBuilder.lua").read_text(encoding="utf-8")
        smoke = (ROOT / "tests/roblox_team_test_smoke.luau").read_text(encoding="utf-8")
        self.assertIn('local relay = part(station, "RelayCore"', world)
        self.assertIn('local relayPrompt = prompt(relay, "RestoreRelayPrompt"', world)
        self.assertIn('station:FindFirstChild("RelayCore")', smoke)
        self.assertIn('relay:FindFirstChild("RestoreRelayPrompt")', smoke)

    def test_sunken_station_has_salvage_and_utility_dressing(self):
        source = (ROOT / "game/src/server/Services/WorldBuilder.lua").read_text(encoding="utf-8")
        for required in (
            "supplyCrate", "CrateBody", "CrateLid", "CrateSafetyStripe",
            "WallUtilityPipe", "PipeBracket", "SealedSalvageCrateA",
            "SealedSalvageCrateB", "SealedSalvageCrateC", "SealedSalvageCrateD",
        ):
            self.assertIn(required, source)

    def test_headquarters_has_crew_prep_and_common_area(self):
        source = (ROOT / "game/src/server/Services/WorldBuilder.lua").read_text(encoding="utf-8")
        for required in (
            "equipmentLocker", "CrewEquipmentLocker", "LockerDoor", "LockerStatus",
            "TheatreMapDisplay", "CommonsFloorMat", "CommonsBenchSeat", "CommonsBenchBack",
        ):
            self.assertIn(required, source)

    def test_extraction_has_a_dedicated_landing_pad_and_open_frame(self):
        source = (ROOT / "game/src/server/Services/WorldBuilder.lua").read_text(encoding="utf-8")
        for required in (
            "ExtractionPad", "ExtractionPylon", "ExtractionPylonLamp",
            "ExtractionPadMark", "ExtractionContainmentRail", "ExtractionBeacon",
        ):
            self.assertIn(required, source)
        self.assertIn('beacon.Shape = Enum.PartType.Cylinder', source)
        self.assertIn('local extractionPrompt = prompt(beacon, "ExtractionPrompt"', source)

    def test_smoke_test_checks_generated_world_and_remotes(self):
        source = (ROOT / "tests/roblox_team_test_smoke.luau").read_text(encoding="utf-8")
        for required in ("ExpeditionWorld", "Headquarters", "SunkenStation", "ExpeditionState", "GetExpeditionState", "EXPEDITION_TEAM_TEST_SMOKE_OK"):
            self.assertIn(required, source)

    def test_operations_hud_scales_to_narrow_viewports(self):
        source = (ROOT / "game/src/client/ExpeditionClient.client.lua").read_text(encoding="utf-8")
        self.assertIn('Instance.new("UIScale")', source)
        self.assertIn("camera.ViewportSize.X / 430", source)
        self.assertIn("math.clamp", source)
        self.assertIn('GetPropertyChangedSignal("ViewportSize")', source)

    def test_ai_maintenance_prompt_preserves_contract_flow(self):
        source = (ROOT / "scripts/cloudflare_ai_agent.py").read_text(encoding="utf-8")
        self.assertIn("selects the contract BEFORE boarding the pod", source)
        self.assertIn("regardless of whether the player is seated", source)
        self.assertIn("contractId == nil", source)

    def test_design_and_readme_describe_new_game(self):
        design = (ROOT / "docs/GAME_DESIGN.md").read_text(encoding="utf-8")
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        for phrase in ("recovery organisation", "Sunken Station", "every player", "3–5 seconds"):
            self.assertIn(phrase, design)
        self.assertIn("Expedition Recovery", readme)
        self.assertNotIn("Night Shift: Signal Desk", readme)


if __name__ == "__main__":
    unittest.main()
