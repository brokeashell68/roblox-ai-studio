local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local GameConfig = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("GameConfig"))
local AnomalyCatalog = require(script.Parent:WaitForChild("AnomalyCatalog"))
local FacilityBuilder = require(script.Parent:WaitForChild("FacilityBuilder"))

local RoundService = {}

local phase = "Intermission"
local activeAnomaly = nil
local roundEndsAt = 0
local teamScore = 0
local mistakes = 0
local lastReportAt = {}

local roundStatus
local submitReport

local ROOM_OPTIONS = {
    { Id = "control_room", Label = "Control Room" },
    { Id = "security_office", Label = "Security Office" },
    { Id = "entrance", Label = "Entrance" },
}

local CATEGORY_OPTIONS = {
    { Id = "VisualChange", Label = "Visual change" },
    { Id = "ObjectState", Label = "Object / state" },
    { Id = "SuspiciousVisitor", Label = "Suspicious visitor" },
}

local function remainingSeconds()
    if phase ~= "Active" then
        return 0
    end
    return math.max(0, math.ceil(roundEndsAt - workspace:GetServerTimeNow()))
end

local function publicState()
    return {
        phase = phase,
        remaining = remainingSeconds(),
        hint = activeAnomaly and activeAnomaly.PublicHint or "Prepare for the next shift.",
        teamScore = teamScore,
        mistakes = mistakes,
        maxMistakes = GameConfig.MaxMistakes,
        result = phase == "Debrief" and (teamScore > 0 and "Anomaly identified." or "Shift ended. The anomaly was missed.") or "",
        rooms = ROOM_OPTIONS,
        categories = CATEGORY_OPTIONS,
    }
end

local function broadcastState()
    workspace:SetAttribute("NightShiftPhase", phase)
    workspace:SetAttribute("NightShiftRemainingSeconds", remainingSeconds())
    workspace:SetAttribute("NightShiftMistakes", mistakes)
    workspace:SetAttribute("NightShiftTeamScore", teamScore)
    roundStatus:FireAllClients(publicState())
end

local function finishRound(success)
    if phase ~= "Active" then
        return
    end
    phase = "Debrief"
    roundEndsAt = 0
    if not success then
        activeAnomaly = nil
    end
    broadcastState()
end

local function startRound()
    activeAnomaly = AnomalyCatalog[math.random(1, #AnomalyCatalog)]
    teamScore = 0
    mistakes = 0
    lastReportAt = {}
    phase = "Active"
    roundEndsAt = workspace:GetServerTimeNow() + GameConfig.RoundDurationSeconds
    FacilityBuilder.ApplyAnomaly(activeAnomaly.Id)
    broadcastState()
end

local function isAllowedOption(options, value)
    for _, option in ipairs(options) do
        if option.Id == value then
            return true
        end
    end
    return false
end

local function handleReport(player, payload)
    if phase ~= "Active" then
        return { success = false, reason = "RoundNotActive" }
    end

    if typeof(payload) ~= "table"
        or typeof(payload.roomId) ~= "string"
        or typeof(payload.categoryId) ~= "string" then
        return { success = false, reason = "InvalidPayload" }
    end

    if not isAllowedOption(ROOM_OPTIONS, payload.roomId)
        or not isAllowedOption(CATEGORY_OPTIONS, payload.categoryId) then
        return { success = false, reason = "InvalidChoice" }
    end

    local now = os.clock()
    local previous = lastReportAt[player.UserId] or 0
    if now - previous < GameConfig.ReportCooldownSeconds then
        return { success = false, reason = "RateLimited" }
    end
    lastReportAt[player.UserId] = now

    if payload.roomId == activeAnomaly.RoomId and payload.categoryId == activeAnomaly.Category then
        teamScore += 1
        finishRound(true)
        return { success = true, reason = "CorrectReport" }
    end

    mistakes += 1
    if mistakes >= GameConfig.MaxMistakes then
        finishRound(false)
    else
        broadcastState()
    end
    return { success = false, reason = "IncorrectReport", mistakes = mistakes }
end

function RoundService.Init()
    FacilityBuilder.Build()

    local remotesFolder = ReplicatedStorage:FindFirstChild("Remotes")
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
    Players.PlayerAdded:Connect(function()
        task.defer(broadcastState)
    end)

    task.spawn(function()
        task.wait(GameConfig.IntermissionSeconds)
        while true do
            startRound()
            while phase == "Active" and remainingSeconds() > 0 do
                task.wait(1)
                broadcastState()
            end
            if phase == "Active" then
                finishRound(false)
            end
            task.wait(GameConfig.DebriefSeconds)
            phase = "Intermission"
            activeAnomaly = nil
            FacilityBuilder.ApplyAnomaly("")
            broadcastState()
            task.wait(GameConfig.IntermissionSeconds)
        end
    end)
end

return RoundService
