-- Touch-friendly expedition HUD, ready control and short travel fade.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")
local player = Players.LocalPlayer
local remotes = ReplicatedStorage:WaitForChild("Remotes")
local stateEvent = remotes:WaitForChild("ExpeditionState")
local getState = remotes:WaitForChild("GetExpeditionState")
local chooseContract = remotes:WaitForChild("ChooseContract")
local setReady = remotes:WaitForChild("SetReady")
local boardOpened = remotes:WaitForChild("ContractBoardOpened")

local gui = Instance.new("ScreenGui")
gui.Name, gui.ResetOnSpawn, gui.IgnoreGuiInset = "ExpeditionHUD", false, true
gui.Parent = player:WaitForChild("PlayerGui")

local panel = Instance.new("Frame")
panel.Name, panel.AnchorPoint = "OperationsPanel", Vector2.new(0, 0.5)
panel.Position, panel.Size = UDim2.fromScale(0.025, 0.53), UDim2.fromOffset(350, 245)
panel.BackgroundColor3, panel.BackgroundTransparency, panel.BorderSizePixel = Color3.fromRGB(12, 22, 34), 0.08, 0
panel.Parent = gui

-- Keep the fixed-layout operations panel inside narrow mobile viewports.
local uiScale = Instance.new("UIScale")
uiScale.Parent = panel
local function updateUiScale()
    local camera = workspace.CurrentCamera
    if camera then
        uiScale.Scale = math.clamp(camera.ViewportSize.X / 430, 0.72, 1)
    end
end
updateUiScale()
local function watchCamera(camera)
    if camera then
        camera:GetPropertyChangedSignal("ViewportSize"):Connect(updateUiScale)
    end
end
watchCamera(workspace.CurrentCamera)
workspace:GetPropertyChangedSignal("CurrentCamera"):Connect(function()
    watchCamera(workspace.CurrentCamera)
    updateUiScale()
end)
local corner = Instance.new("UICorner")
corner.CornerRadius, corner.Parent = UDim.new(0, 14), panel
local stroke = Instance.new("UIStroke")
stroke.Color, stroke.Transparency, stroke.Thickness, stroke.Parent = Color3.fromRGB(66, 219, 220), 0.35, 1.5, panel

local function label(name, text, y, height, font, color)
    local item = Instance.new("TextLabel")
    item.Name, item.Position, item.Size = name, UDim2.fromOffset(16, y), UDim2.new(1, -32, 0, height)
    item.BackgroundTransparency, item.Text = 1, text
    item.TextColor3, item.Font, item.TextSize = color or Color3.fromRGB(220, 234, 240), font or Enum.Font.Gotham, 14
    item.TextWrapped, item.TextXAlignment, item.Parent = true, Enum.TextXAlignment.Left, panel
    return item
end

local heading = label("Heading", "RECOVERY OPERATIONS", 12, 22, Enum.Font.GothamBold, Color3.fromRGB(66, 219, 220))
heading.TextSize = 15
local phaseLabel = label("Phase", "CONNECTING...", 40, 24, Enum.Font.GothamBold)
local contractLabel = label("Contract", "Select a contract at headquarters.", 72, 48)
local crewLabel = label("Crew", "Crew: waiting for team", 125, 40)
local objectiveLabel = label("Objective", "OBJECTIVE  /  Awaiting deployment", 168, 34, Enum.Font.GothamSemibold, Color3.fromRGB(255, 177, 84))

local function button(name, text, y, color)
    local b = Instance.new("TextButton")
    b.Name, b.Position, b.Size = name, UDim2.fromOffset(16, y), UDim2.new(1, -32, 0, 34)
    b.BackgroundColor3, b.BorderSizePixel, b.Text = color, 0, text
    b.TextColor3, b.Font, b.TextSize, b.Parent = Color3.fromRGB(8, 18, 27), Enum.Font.GothamBold, 13, panel
    local c = Instance.new("UICorner")
    c.CornerRadius, c.Parent = UDim.new(0, 8), b
    return b
end

local contractButton = button("ContractButton", "SELECT SUNKEN STATION CONTRACT", 205, Color3.fromRGB(255, 177, 84))
local readyButton = button("ReadyButton", "I'M READY", 205, Color3.fromRGB(66, 219, 220))
readyButton.Visible = false

local fade = Instance.new("Frame")
fade.Name, fade.Size, fade.BackgroundColor3 = "TransportFade", UDim2.fromScale(1, 1), Color3.new(0, 0, 0)
fade.BackgroundTransparency, fade.Visible, fade.ZIndex = 1, false, 20
fade.Parent = gui

local latestState
local boardOpen = false
local function applyState(state)
    latestState = state
    phaseLabel.Text = string.upper(state.phase or "UNKNOWN")
    contractLabel.Text = (state.contractName or "NO CONTRACT") .. "\n" .. (state.description or "")
    local lines = {}
    for _, member in ipairs(state.crew or {}) do
        table.insert(lines, string.format("%s  %s", member.name, member.ready and "READY" or (member.seated and "SEATED" or "NOT IN POD")))
    end
    crewLabel.Text = #lines > 0 and table.concat(lines, "\n") or "Crew: waiting for team"

    if state.phase == "Lobby" then
        objectiveLabel.Text = state.localSeated and (state.localReady and "READY — WAITING FOR EVERYONE" or "EVERYONE MUST BE READY TO DEPART") or "OBJECTIVE  /  Board a seat in the pod"
        contractButton.Visible = boardOpen and not state.localReady and not state.localSeated
        readyButton.Visible = state.localSeated
        readyButton.Text = state.localReady and "READY — WAITING FOR CREW" or "I'M READY"
        readyButton.Active, readyButton.AutoButtonColor = not state.localReady, not state.localReady
    elseif state.phase == "Departing" then
        boardOpen = false
        objectiveLabel.Text = "All crew ready. Departure sequence initiated."
        contractButton.Visible, readyButton.Visible = false, false
    elseif state.phase == "Arrival" then
        objectiveLabel.Text = "Arrival hatch opening..."
        contractButton.Visible, readyButton.Visible = false, false
    elseif state.phase == "Active" then
        objectiveLabel.Text = state.objectiveComplete and "RELAY RESTORED  /  PROCEED TO EXTRACTION" or "OBJECTIVE  /  Restore the station relay"
        contractButton.Visible, readyButton.Visible = false, false
    elseif state.phase == "Returning" then
        objectiveLabel.Text = "Extraction confirmed. Returning to headquarters..."
        contractButton.Visible, readyButton.Visible = false, false
    elseif state.phase == "Debrief" then
        objectiveLabel.Text = "Contract complete. Crew returned to headquarters."
        contractButton.Visible, readyButton.Visible = false, false
    end
end

contractButton.Activated:Connect(function()
    local ok, result = pcall(function() return chooseContract:InvokeServer("sunken_station_relay") end)
    if not ok or not result.success then objectiveLabel.Text = "Contract selection failed. Try again."
    else
        boardOpen = false
        contractButton.Visible = false
        objectiveLabel.Text = "Contract selected. Board the pod and take a seat."
    end
end)

readyButton.Activated:Connect(function()
    local ok, result = pcall(function() return setReady:InvokeServer(true) end)
    if not ok or not result.success then
        objectiveLabel.Text = result and result.reason == "EnterThePodFirst" and "Take a seat before readying up." or "Could not ready up. Try again."
    end
end)

boardOpened.OnClientEvent:Connect(function()
    boardOpen = true
    if latestState then applyState(latestState) end
end)

stateEvent.OnClientEvent:Connect(function(state)
    if state.phase == "Departing" and (not latestState or latestState.phase ~= "Departing") then
        fade.Visible, fade.BackgroundTransparency = true, 1
        TweenService:Create(fade, TweenInfo.new(0.45), { BackgroundTransparency = 0 }):Play()
    elseif state.phase == "Arrival" then
        task.delay(0.35, function()
            TweenService:Create(fade, TweenInfo.new(0.55), { BackgroundTransparency = 1 }):Play()
            task.wait(0.6)
            fade.Visible = false
        end)
    end
    applyState(state)
end)

local ok, initial = pcall(function() return getState:InvokeServer() end)
if ok and initial then applyState(initial) end
