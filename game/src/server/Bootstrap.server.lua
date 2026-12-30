-- Server entry point for the first playable prototype slice.
local RoundService = require(script.Parent:WaitForChild("Services"):WaitForChild("RoundService"))

RoundService.Init()
print("[Night Shift: Signal Desk] Server started.")
