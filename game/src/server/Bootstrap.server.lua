-- Server entry point for the first cooperative expedition slice.
local WorldBuilder = require(script.Parent:WaitForChild("Services"):WaitForChild("WorldBuilder"))
local ExpeditionService = require(script.Parent:WaitForChild("Services"):WaitForChild("ExpeditionService"))
local world = WorldBuilder.Build()
ExpeditionService.Init(world)
print("[Expedition Recovery] Server started.")
