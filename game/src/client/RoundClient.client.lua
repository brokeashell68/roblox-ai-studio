local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local player = Players.LocalPlayer
local remotes = ReplicatedStorage:WaitForChild("Remotes")
local roundStatus = remotes:WaitForChild("RoundStatus")
local submitReport = remotes:WaitForChild("SubmitReport")

local selectedRoom = nil
local selectedCategory = nil
local roomButtons = {}
local categoryButtons = {}
local latestState = nil

local gui = Instance.new("ScreenGui")
gui.Name = "NightShiftHUD"
gui.ResetOnSpawn = false
gui.Parent = player:WaitForChild("PlayerGui")

local panel = Instance.new("Frame")
panel.Name = "Panel"
panel.AnchorPoint = Vector2.new(0.5, 0)
panel.Position = UDim2.fromScale(0.5, 0.025)
panel.Size = UDim2.new(0.94, 0, 0, 330)
panel.BackgroundColor3 = Color3.fromRGB(16, 24, 34)
panel.BackgroundTransparency = 0.08
panel.BorderSizePixel = 0
panel.Parent = gui

local panelCorner = Instance.new("UICorner")
panelCorner.CornerRadius = UDim.new(0, 12)
panelCorner.Parent = panel

local function makeLabel(name, text, position, size, fontSize)
    local label = Instance.new("TextLabel")
    label.Name = name
    label.Position = position
    label.Size = size
    label.BackgroundTransparency = 1
    label.Text = text
    label.TextColor3 = Color3.fromRGB(235, 242, 250)
    label.Font = Enum.Font.Gotham
    label.TextSize = fontSize
    label.TextWrapped = true
    label.TextXAlignment = Enum.TextXAlignment.Left
    label.Parent = panel
    return label
end

local title = makeLabel("Title", "NIGHT SHIFT  /  SIGNAL DESK", UDim2.fromOffset(14, 8), UDim2.new(1, -28, 0, 28), 18)
title.Font = Enum.Font.GothamBold

local statusLabel = makeLabel("Status", "Connecting to shift desk...", UDim2.fromOffset(14, 40), UDim2.new(1, -28, 0, 24), 14)
local hintLabel = makeLabel("Hint", "Wait for the briefing.", UDim2.fromOffset(14, 68), UDim2.new(1, -28, 0, 42), 14)

makeLabel("RoomHeading", "WHERE did you spot it?", UDim2.fromOffset(14, 114), UDim2.new(1, -28, 0, 20), 13)
local roomFrame = Instance.new("Frame")
roomFrame.Position = UDim2.fromOffset(14, 137)
roomFrame.Size = UDim2.new(1, -28, 0, 42)
roomFrame.BackgroundTransparency = 1
roomFrame.Parent = panel

local roomLayout = Instance.new("UIGridLayout")
roomLayout.CellPadding = UDim2.fromOffset(6, 0)
roomLayout.CellSize = UDim2.new(1/3, -5, 1, 0)
roomLayout.Parent = roomFrame

makeLabel("CategoryHeading", "WHAT kind of anomaly?", UDim2.fromOffset(14, 184), UDim2.new(1, -28, 0, 20), 13)
local categoryFrame = Instance.new("Frame")
categoryFrame.Position = UDim2.fromOffset(14, 207)
categoryFrame.Size = UDim2.new(1, -28, 0, 42)
categoryFrame.BackgroundTransparency = 1
categoryFrame.Parent = panel

local categoryLayout = Instance.new("UIGridLayout")
categoryLayout.CellPadding = UDim2.fromOffset(6, 0)
categoryLayout.CellSize = UDim2.new(1/3, -5, 1, 0)
categoryLayout.Parent = categoryFrame

local function styleButton(button, selected)
    button.BackgroundColor3 = selected and Color3.fromRGB(35, 112, 145) or Color3.fromRGB(43, 55, 69)
end

local function makeChoiceButton(parent, text, callback)
    local button = Instance.new("TextButton")
    button.Text = text
    button.TextColor3 = Color3.fromRGB(245, 248, 252)
    button.TextSize = 12
    button.TextWrapped = true
    button.Font = Enum.Font.GothamSemibold
    button.BackgroundColor3 = Color3.fromRGB(43, 55, 69)
    button.BorderSizePixel = 0
    button.Parent = parent
    local corner = Instance.new("UICorner")
    corner.CornerRadius = UDim.new(0, 7)
    corner.Parent = button
    button.Activated:Connect(callback)
    return button
end

local function refreshChoices()
    for id, button in pairs(roomButtons) do
        styleButton(button, id == selectedRoom)
    end
    for id, button in pairs(categoryButtons) do
        styleButton(button, id == selectedCategory)
    end
end

local submitButton = Instance.new("TextButton")
submitButton.Name = "SubmitReport"
submitButton.Position = UDim2.fromOffset(14, 262)
submitButton.Size = UDim2.new(1, -28, 0, 36)
submitButton.Active = false
submitButton.Text = "SUBMIT REPORT"
submitButton.TextColor3 = Color3.fromRGB(255, 255, 255)
submitButton.TextSize = 14
submitButton.Font = Enum.Font.GothamBold
submitButton.BackgroundColor3 = Color3.fromRGB(25, 126, 92)
submitButton.BorderSizePixel = 0
submitButton.Parent = panel

local submitCorner = Instance.new("UICorner")
submitCorner.CornerRadius = UDim.new(0, 8)
submitCorner.Parent = submitButton

local feedbackLabel = makeLabel("Feedback", "Select a room and anomaly type.", UDim2.fromOffset(14, 300), UDim2.new(1, -28, 0, 22), 12)
feedbackLabel.TextColor3 = Color3.fromRGB(170, 190, 210)

local function applyState(state)
    local previousPhase = latestState and latestState.phase
    latestState = state
    statusLabel.Text = string.format("%s   |   %ds   |   Found: %d/%d   |   Errors: %d/%d",
        state.phase, state.remaining or 0, state.teamScore or 0, state.targetAnomalies or 1, state.mistakes or 0, state.maxMistakes or 3)
    hintLabel.Text = state.hint or ""

    if state.phase == "Active" and previousPhase ~= "Active" then
        selectedRoom = nil
        selectedCategory = nil
        refreshChoices()
    end

    if state.phase == "Active" then
        submitButton.Active = true
        submitButton.AutoButtonColor = true
        submitButton.Text = "SUBMIT REPORT"
    elseif state.phase == "Debrief" then
        submitButton.Active = false
        submitButton.AutoButtonColor = false
        submitButton.Text = state.result or "SHIFT COMPLETE"
    else
        submitButton.Active = false
        submitButton.AutoButtonColor = false
        submitButton.Text = "NEXT SHIFT STARTING"
    end

    for _, option in ipairs(state.rooms or {}) do
        if not roomButtons[option.Id] then
            roomButtons[option.Id] = makeChoiceButton(roomFrame, option.Label, function()
                selectedRoom = option.Id
                refreshChoices()
            end)
        end
    end

    for _, option in ipairs(state.categories or {}) do
        if not categoryButtons[option.Id] then
            categoryButtons[option.Id] = makeChoiceButton(categoryFrame, option.Label, function()
                selectedCategory = option.Id
                refreshChoices()
            end)
        end
    end
end

submitButton.Activated:Connect(function()
    if not latestState or latestState.phase ~= "Active" then
        return
    end
    if not selectedRoom or not selectedCategory then
        feedbackLabel.Text = "Choose both a room and an anomaly type."
        return
    end

    submitButton.Active = false
    local ok, result = pcall(function()
        return submitReport:InvokeServer({
            roomId = selectedRoom,
            categoryId = selectedCategory,
        })
    end)
    local canSubmit = latestState ~= nil and latestState.phase == "Active"
    submitButton.Active = canSubmit
    submitButton.AutoButtonColor = canSubmit

    if not ok then
        feedbackLabel.Text = "Report failed to send. Try again."
    elseif result.reason == "CharacterUnavailable" then
        feedbackLabel.Text = "Wait for your character to load before reporting."
    elseif result.success then
        feedbackLabel.Text = result.remaining == 0 and "Shift secured!" or "Correct report! Keep inspecting."
    elseif result.reason == "IncorrectReport" then
        local mistakesLeft = math.max(0, (latestState.maxMistakes or 3) - (result.mistakes or latestState.mistakes or 0))
        if mistakesLeft == 0 then
            feedbackLabel.Text = "No mistakes left. Shift ended."
        else
            feedbackLabel.Text = string.format("Not quite. %d mistakes left.", mistakesLeft)
        end
    elseif result.reason == "TooFarFromRoom" then
        feedbackLabel.Text = "Move closer to that room before reporting."
    elseif result.reason == "RateLimited" then
        feedbackLabel.Text = "Wait a moment before reporting again."
    else
        feedbackLabel.Text = "Report not accepted: " .. tostring(result.reason)
    end
end)

roundStatus.OnClientEvent:Connect(applyState)
