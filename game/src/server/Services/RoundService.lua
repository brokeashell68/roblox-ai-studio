local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local GameConfig = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("GameConfig"))
local AnomalyCatalog = require(script.Parent:WaitForChild("AnomalyCatalog"))
local FacilityBuilder = require(script.Parent:WaitForChild("FacilityBuilder"))

local RoundService = {}

local phase = "Intermission"
local activeAnomalies = {}
local roundSucceeded = false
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

local ROOM_CENTERS = {
    control_room = Vector3.new(-38, 0, 0),
    security_office = Vector3.new(0, 0, 0),
    entrance = Vector3.new(38, 0, 0),
}
local MAX_REPORT_DISTANCE = 24

local function remainingSeconds()
    if phase ~= "Active" then
        return 0
    end
    return math.max(0, math.ceil(roundEndsAt - workspace:GetServerTimeNow()))
end

local function publicState()
    local currentHint = activeAnomalies[1] and activeAnomalies[1].PublicHint or "Prepare for the next shift."
    local result = ""
    if phase == "Debrief" then
        if roundSucceeded then
            result = string.format("Shift secured: %d anomalies identified.", teamScore)
        else
            result = string.format("Shift ended: %d/%d anomalies identified.", teamScore, GameConfig.AnomaliesPerRound)
        end
    end

    return {
        phase = phase,
        remaining = remainingSeconds(),
        hint = currentHint,
        teamScore = teamScore,
        targetAnomalies = GameConfig.AnomaliesPerRound,
        mistakes = mistakes,
        maxMistakes = GameConfig.MaxMistakes,
        result = result,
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
    roundSucceeded = success
    if not success then
        activeAnomalies = {}
    end
    broadcastState()
end

local function applyActiveAnomalies()
    local anomalyIds = {}
    for _, anomaly in ipairs(activeAnomalies) do
        table.insert(anomalyIds, anomaly.Id)
    end
    FacilityBuilder.ApplyAnomalies(anomalyIds)
end

local function startRound()
    activeAnomalies = {}
    local selectedRooms = {}
    while #activeAnomalies < GameConfig.AnomaliesPerRound do
        local eligible = {}
        for _, anomaly in ipairs(AnomalyCatalog) do
            if not selectedRooms[anomaly.RoomId] then
                table.insert(eligible, anomaly)
            end
        end
        if #eligible == 0 then
            error("Anomaly catalog does not contain enough distinct rooms for this round.")
        end
        local selected = eligible[math.random(1, #eligible)]
        selectedRooms[selected.RoomId] = true
        table.insert(activeAnomalies, selected)
    end

    teamScore = 0
    mistakes = 0
    lastReportAt = {}
    roundSucceeded = false
    phase = "Active"
    roundEndsAt = workspace:GetServerTimeNow() + GameConfig.RoundDurationSeconds
    applyActiveAnomalies()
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
    local character = player.Character
    local root = character and character:FindFirstChild("HumanoidRootPart")
    if not root or not root:IsA("BasePart") then
        return { success = false, reason = "CharacterUnavailable" }
    end

    local offset = root.Position - ROOM_CENTERS[payload.roomId]
    local horizontalDistance = Vector3.new(offset.X, 0, offset.Z).Magnitude
    if horizontalDistance > MAX_REPORT_DISTANCE or math.abs(offset.Y) > 12 then
        return { success = false, reason = "TooFarFromRoom" }
    end


    local now = os.clock()
    local previous = lastReportAt[player.UserId] or 0
    if now - previous < GameConfig.ReportCooldownSeconds then
        return { success = false, reason = "RateLimited" }
    end
    lastReportAt[player.UserId] = now

    local matchedIndex = nil
    for index, anomaly in ipairs(activeAnomalies) do
        if payload.roomId == anomaly.RoomId and payload.categoryId == anomaly.Category then
            matchedIndex = index
            break
        end
    end

    if matchedIndex then
        table.remove(activeAnomalies, matchedIndex)
        teamScore += 1
        if #activeAnomalies == 0 then
            finishRound(true)
        else
            applyActiveAnomalies()
            broadcastState()
        end
        return { success = true, reason = "CorrectReport", remaining = #activeAnomalies }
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
            activeAnomalies = {}
            FacilityBuilder.ApplyAnomalies({})
            broadcastState()
            task.wait(GameConfig.IntermissionSeconds)
        end
    end)
end

return RoundService
