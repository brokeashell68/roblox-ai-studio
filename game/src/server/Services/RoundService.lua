local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local GameConfig = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("GameConfig"))
local AnomalyCatalog = require(script.Parent:WaitForChild("AnomalyCatalog"))

local RoundService = {}

local phase = "Waiting"
local activeAnomaly = nil
local roundEndsAt = 0
local teamScore = 0
local reportedByUserId = {}
local lastReportAt = {}

local remotesFolder
local roundStatus
local submitReport

local function publicState()
    return {
        phase = phase,
        duration = GameConfig.RoundDurationSeconds,
        endsAt = roundEndsAt,
        teamScore = teamScore,
    }
end

local function broadcastState()
    if roundStatus then
        roundStatus:FireAllClients(publicState())
    end
end

local function endRound()
    if phase ~= "Active" then
        return
    end

    phase = "Debrief"
    roundEndsAt = 0
    broadcastState()
end

local function startRound()
    if phase == "Active" then
        return
    end

    activeAnomaly = AnomalyCatalog[math.random(1, #AnomalyCatalog)]
    reportedByUserId = {}
    lastReportAt = {}
    teamScore = 0
    phase = "Active"
    roundEndsAt = workspace:GetServerTimeNow() + GameConfig.RoundDurationSeconds

    broadcastState()
    task.delay(GameConfig.RoundDurationSeconds, endRound)
end

local function handleReport(player, payload)
    if phase ~= "Active" then
        return { success = false, reason = "RoundNotActive" }
    end

    if typeof(payload) ~= "table"
        or typeof(payload.anomalyId) ~= "string"
        or typeof(payload.roomId) ~= "string" then
        return { success = false, reason = "InvalidPayload" }
    end

    local now = os.clock()
    local previous = lastReportAt[player.UserId] or 0
    if now - previous < 1.5 then
        return { success = false, reason = "RateLimited" }
    end
    lastReportAt[player.UserId] = now

    if reportedByUserId[player.UserId] then
        return { success = false, reason = "AlreadyReported" }
    end

    if payload.anomalyId ~= activeAnomaly.Id or payload.roomId ~= activeAnomaly.RoomId then
        return { success = false, reason = "IncorrectReport" }
    end

    reportedByUserId[player.UserId] = true
    teamScore += 1
    broadcastState()

    return { success = true, reason = "CorrectReport" }
end

function RoundService.Init()
    remotesFolder = ReplicatedStorage:FindFirstChild("Remotes")
    if not remotesFolder then
        remotesFolder = Instance.new("Folder")
        remotesFolder.Name = "Remotes"
        remotesFolder.Parent = ReplicatedStorage
    end

    roundStatus = remotesFolder:FindFirstChild("RoundStatus")
    if not roundStatus then
        roundStatus = Instance.new("RemoteEvent")
        roundStatus.Name = "RoundStatus"
        roundStatus.Parent = remotesFolder
    end

    submitReport = remotesFolder:FindFirstChild("SubmitReport")
    if not submitReport then
        submitReport = Instance.new("RemoteFunction")
        submitReport.Name = "SubmitReport"
        submitReport.Parent = remotesFolder
    end

    submitReport.OnServerInvoke = handleReport

    Players.PlayerAdded:Connect(function(player)
        if phase ~= "Waiting" then
            roundStatus:FireClient(player, publicState())
        end
    end)

    task.delay(5, startRound)
end

return RoundService
