-- Server-authoritative contract, crew readiness, transport and extraction.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")
local Config = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("GameConfig"))
local Service = {}

local world, phase, contractId, readyByUserId, objectiveComplete
local stateEvent
local boardOpened
local boardOpenedByUserId

local contracts = {
    [Config.ContractId] = {
        name = Config.ContractName,
        location = "Sunken Station",
        objective = Config.ObjectiveName,
        description = "Enter the flooded station, restore the relay, and extract the crew.",
    },
}

local function humanoidFor(player)
    local character = player.Character
    return character and character:FindFirstChildOfClass("Humanoid")
end

-- ProximityPrompt events must be checked on the server; client-side prompt
-- visibility and activation distance are not security boundaries.
local function nearPrompt(player, prompt)
    local character = player.Character
    local root = character and character:FindFirstChild("HumanoidRootPart")
    local humanoid = character and character:FindFirstChildOfClass("Humanoid")
    local target = prompt and prompt.Parent
    if not root or not humanoid or humanoid.Health <= 0 or not target or not target:IsA("BasePart") then
        return false
    end
    return (root.Position - target.Position).Magnitude <= prompt.MaxActivationDistance + 2
end

local function seated(player)
    local humanoid = humanoidFor(player)
    if not humanoid then return false end
    for _, seat in ipairs(world.headquarters.seats) do
        if seat.Occupant == humanoid then return true end
    end
    return false
end

local function crewSnapshot()
    local crew = {}
    for _, player in ipairs(Players:GetPlayers()) do
        table.insert(crew, {
            userId = player.UserId,
            name = player.DisplayName,
            seated = seated(player),
            ready = readyByUserId[player.UserId] == true,
        })
    end
    return crew
end

local function snapshot(player)
    local contract = contracts[contractId]
    return {
        phase = phase,
        contractId = contractId,
        contractName = contract.name,
        location = contract.location,
        objective = contract.objective,
        description = contract.description,
        objectiveComplete = objectiveComplete,
        crew = crewSnapshot(),
        localSeated = player and seated(player) or false,
        localReady = player and readyByUserId[player.UserId] == true or false,
        maxCrewSize = Config.MaxCrewSize,
    }
end

local function broadcast()
    for _, player in ipairs(Players:GetPlayers()) do
        stateEvent:FireClient(player, snapshot(player))
    end
end

local function allReady()
    local crew = Players:GetPlayers()
    if #crew == 0 or #crew > Config.MaxCrewSize then return false end
    for _, player in ipairs(crew) do
        if not seated(player) or readyByUserId[player.UserId] ~= true then
            return false
        end
    end
    return true
end

local function teleportCrewToPod()
    for index, player in ipairs(Players:GetPlayers()) do
        local character = player.Character
        local root = character and character:FindFirstChild("HumanoidRootPart")
        local seat = world.expedition.arrivalSeats[index]
        if root and seat then root.CFrame = seat.CFrame + Vector3.new(0, 3, 0) end
    end
end

local function stepOutOfPod()
    for index, player in ipairs(Players:GetPlayers()) do
        local character = player.Character
        local root = character and character:FindFirstChild("HumanoidRootPart")
        local humanoid = humanoidFor(player)
        if humanoid then humanoid.Sit = false end
        if root then root.CFrame = world.expedition.missionSpawn + Vector3.new((index - 1) * 3, 0, 0) end
    end
end

local function depart()
    if phase ~= "Lobby" or not allReady() then return end
    phase = "Departing"
    broadcast()
    task.spawn(function()
        task.wait(Config.DepartureFadeSeconds)
        if phase ~= "Departing" then return end
        teleportCrewToPod()
        phase = "Arrival"
        broadcast()
        local door = world.expedition.arrivalDoor
        local closed = door:GetAttribute("ClosedCFrame")
        if closed then
            TweenService:Create(door, TweenInfo.new(0.65, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), {
                CFrame = closed + Vector3.new(0, 8, 0),
            }):Play()
        end
        task.wait(Config.ArrivalSequenceSeconds)
        stepOutOfPod()
        phase = "Active"
        broadcast()
    end)
end

local function chooseContract(player, id)
    if phase ~= "Lobby" then return { success = false, reason = "ExpeditionAlreadyStarted" } end
    if not boardOpenedByUserId[player.UserId] then return { success = false, reason = "OpenContractBoardFirst" } end
    if typeof(id) ~= "string" or not contracts[id] then return { success = false, reason = "UnknownContract" } end
    contractId = id
    boardOpenedByUserId[player.UserId] = nil
    table.clear(readyByUserId)
    broadcast()
    return { success = true }
end

local function setReady(player, ready)
    if phase ~= "Lobby" then return { success = false, reason = "ExpeditionAlreadyStarted" } end
    if typeof(ready) ~= "boolean" then return { success = false, reason = "InvalidReadyState" } end
    if ready and not seated(player) then return { success = false, reason = "EnterThePodFirst" } end
    readyByUserId[player.UserId] = ready and true or nil
    broadcast()
    if allReady() then depart() end
    return { success = true }
end

local function restoreRelay(player)
    if phase ~= "Active" or objectiveComplete or not nearPrompt(player, world.expedition.relayPrompt) then return end
    objectiveComplete = true
    world.expedition.relayPrompt.Enabled = false
    world.expedition.relay.Color = Color3.fromRGB(66, 219, 220)
    world.expedition.extractionPrompt.Enabled = true
    broadcast()
end

local function extractCrew(player)
    if phase ~= "Active" or not objectiveComplete or not nearPrompt(player, world.expedition.extractionPrompt) then return end
    phase = "Returning"
    broadcast()
    task.wait(1.1)
    for index, crewPlayer in ipairs(Players:GetPlayers()) do
        local character = crewPlayer.Character
        local root = character and character:FindFirstChild("HumanoidRootPart")
        local humanoid = humanoidFor(crewPlayer)
        if humanoid then humanoid.Sit = false end
        if root then root.CFrame = world.headquarters.spawn.CFrame + Vector3.new((index - 1) * 4, 4, 0) end
    end
    phase = "Debrief"
    broadcast()
    task.wait(3)
    objectiveComplete = false
    table.clear(readyByUserId)
    world.expedition.relayPrompt.Enabled = true
    world.expedition.extractionPrompt.Enabled = false
    world.expedition.relay.Color = Color3.fromRGB(255, 177, 84)
    phase = "Lobby"
    broadcast()
end

function Service.Init(builtWorld)
    world, phase, contractId = builtWorld, "Lobby", Config.ContractId
    readyByUserId, objectiveComplete = {}, false
    boardOpenedByUserId = {}
    local remotes = ReplicatedStorage:FindFirstChild("Remotes") or Instance.new("Folder")
    remotes.Name, remotes.Parent = "Remotes", ReplicatedStorage
    stateEvent = remotes:FindFirstChild("ExpeditionState") or Instance.new("RemoteEvent")
    stateEvent.Name, stateEvent.Parent = "ExpeditionState", remotes
    boardOpened = remotes:FindFirstChild("ContractBoardOpened") or Instance.new("RemoteEvent")
    boardOpened.Name, boardOpened.Parent = "ContractBoardOpened", remotes

    local getState = remotes:FindFirstChild("GetExpeditionState") or Instance.new("RemoteFunction")
    getState.Name, getState.Parent = "GetExpeditionState", remotes
    getState.OnServerInvoke = function(player) return snapshot(player) end

    local choose = remotes:FindFirstChild("ChooseContract") or Instance.new("RemoteFunction")
    choose.Name, choose.Parent = "ChooseContract", remotes
    choose.OnServerInvoke = chooseContract

    local ready = remotes:FindFirstChild("SetReady") or Instance.new("RemoteFunction")
    ready.Name, ready.Parent = "SetReady", remotes
    ready.OnServerInvoke = setReady

    for _, seat in ipairs(world.headquarters.seats) do
        local seatPrompt = seat:FindFirstChild("EnterPodSeat")
        if seatPrompt then
            seatPrompt.Triggered:Connect(function(player)
                local humanoid = humanoidFor(player)
                if phase == "Lobby" and humanoid and not seat.Occupant and nearPrompt(player, seatPrompt) then
                    seat:Sit(humanoid)
                    readyByUserId[player.UserId] = nil
                    broadcast()
                end
            end)
        end
        seat:GetPropertyChangedSignal("Occupant"):Connect(function()
            for _, player in ipairs(Players:GetPlayers()) do
                if not seated(player) then readyByUserId[player.UserId] = nil end
            end
            broadcast()
            if allReady() then depart() end
        end)
    end

    world.headquarters.boardPrompt.Triggered:Connect(function(player)
        if phase == "Lobby" and nearPrompt(player, world.headquarters.boardPrompt) then
            boardOpenedByUserId[player.UserId] = true
            boardOpened:FireClient(player)
        end
    end)
    world.expedition.relayPrompt.Triggered:Connect(restoreRelay)
    world.expedition.extractionPrompt.Triggered:Connect(extractCrew)
    Players.PlayerAdded:Connect(function(player)
        readyByUserId[player.UserId] = nil
        task.defer(function()
            stateEvent:FireClient(player, snapshot(player))
            broadcast()
        end)
    end)
    Players.PlayerRemoving:Connect(function(player)
        readyByUserId[player.UserId] = nil
        boardOpenedByUserId[player.UserId] = nil
        task.defer(function()
            broadcast()
            if allReady() then depart() end
        end)
    end)
    broadcast()
end

return Service
