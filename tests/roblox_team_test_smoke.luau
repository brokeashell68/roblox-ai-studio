-- Runs on a private Roblox TEAM_TEST server and verifies the generated first slice.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerScriptService = game:GetService("ServerScriptService")
local world = workspace:WaitForChild("ExpeditionWorld", 30)
assert(world, "Expedition world was not generated")
local headquarters = world:FindFirstChild("Headquarters")
local station = world:FindFirstChild("SunkenStation")
assert(headquarters and station, "Headquarters or Sunken Station is missing")
local departurePod = headquarters:FindFirstChild("DeparturePod")
local arrivalPod = station:FindFirstChild("ArrivalPod")
assert(departurePod and arrivalPod, "Transport pods are missing")
local seatCount = 0
for _, item in ipairs(departurePod:GetChildren()) do
    if item:IsA("Seat") then seatCount += 1 end
end
assert(seatCount == 4, "Departure pod must have four crew seats")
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
return { headquartersExists = true, sunkenStationExists = true, crewSeats = seatCount, relayObjectiveExists = true, extractionExists = true }
