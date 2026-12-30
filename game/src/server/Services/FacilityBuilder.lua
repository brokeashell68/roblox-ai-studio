-- Builds a simple, readable three-room facility for the first playable slice.
local FacilityBuilder = {}

local ROOM_LAYOUT = {
    { Id = "control_room", Label = "CONTROL ROOM", X = -38 },
    { Id = "security_office", Label = "SECURITY OFFICE", X = 0 },
    { Id = "entrance", Label = "ENTRANCE", X = 38 },
}

local function makePart(parent, name, size, position, color, material)
    local part = Instance.new("Part")
    part.Name = name
    part.Size = size
    part.Position = position
    part.Anchored = true
    part.TopSurface = Enum.SurfaceType.Smooth
    part.BottomSurface = Enum.SurfaceType.Smooth
    part.Color = color
    part.Material = material or Enum.Material.SmoothPlastic
    part.Parent = parent
    return part
end

local function addSign(parent, text, position, size)
    local board = makePart(parent, "RoomSign", size, position, Color3.fromRGB(22, 31, 43), Enum.Material.Metal)
    local gui = Instance.new("SurfaceGui")
    gui.Face = Enum.NormalId.Back
    gui.CanvasSize = Vector2.new(600, 160)
    gui.Parent = board

    local label = Instance.new("TextLabel")
    label.Name = "Display"
    label.Size = UDim2.fromScale(1, 1)
    label.BackgroundTransparency = 1
    label.Text = text
    label.TextColor3 = Color3.fromRGB(225, 239, 255)
    label.Font = Enum.Font.GothamBold
    label.TextScaled = true
    label.Parent = gui
    return board
end

local function buildRoom(root, room)
    local model = Instance.new("Model")
    model.Name = room.Id
    model.Parent = root

    local x = room.X
    makePart(model, "Floor", Vector3.new(34, 1, 30), Vector3.new(x, 0, 0), Color3.fromRGB(56, 66, 76), Enum.Material.Concrete)
    makePart(model, "BackWall", Vector3.new(34, 10, 1), Vector3.new(x, 5, -15), Color3.fromRGB(34, 43, 54), Enum.Material.Metal)
    makePart(model, "LeftWall", Vector3.new(1, 10, 30), Vector3.new(x - 17, 5, 0), Color3.fromRGB(34, 43, 54), Enum.Material.Metal)
    makePart(model, "RightWall", Vector3.new(1, 10, 30), Vector3.new(x + 17, 5, 0), Color3.fromRGB(34, 43, 54), Enum.Material.Metal)
    makePart(model, "CeilingLight", Vector3.new(10, 0.3, 3), Vector3.new(x, 9.5, -2), Color3.fromRGB(255, 244, 205), Enum.Material.Neon)
    local roomSign = addSign(model, room.Label, Vector3.new(x, 8.2, -14.0), Vector3.new(14, 2, 0.5))
    if room.Id == "entrance" then
        roomSign.Name = "WelcomeSign"
    end

    if room.Id == "control_room" then
        local desk = makePart(model, "ControlDesk", Vector3.new(12, 3, 3), Vector3.new(x, 2, -3), Color3.fromRGB(75, 53, 39), Enum.Material.Wood)
        local clock = makePart(model, "WallClock", Vector3.new(5, 3, 0.4), Vector3.new(x, 5.3, -14.0), Color3.fromRGB(12, 18, 24), Enum.Material.Metal)
        clock:SetAttribute("NormalText", "SHIFT TIME  02:15")
        local clockGui = Instance.new("SurfaceGui")
        clockGui.Face = Enum.NormalId.Back
        clockGui.CanvasSize = Vector2.new(500, 250)
        clockGui.Parent = clock
        local clockLabel = Instance.new("TextLabel")
        clockLabel.Name = "Display"
        clockLabel.Size = UDim2.fromScale(1, 1)
        clockLabel.BackgroundTransparency = 1
        clockLabel.Text = clock:GetAttribute("NormalText")
        clockLabel.TextColor3 = Color3.fromRGB(95, 255, 160)
        clockLabel.Font = Enum.Font.Code
        clockLabel.TextScaled = true
        clockLabel.Parent = clockGui

        local monitor = makePart(model, "CameraMonitor", Vector3.new(8, 4, 0.5), Vector3.new(x + 10, 5.3, -14.0), Color3.fromRGB(12, 18, 24), Enum.Material.Metal)
        local monitorGui = Instance.new("SurfaceGui")
        monitorGui.Face = Enum.NormalId.Back
        monitorGui.CanvasSize = Vector2.new(500, 250)
        monitorGui.Parent = monitor
        local monitorLabel = Instance.new("TextLabel")
        monitorLabel.Name = "Display"
        monitorLabel.Size = UDim2.fromScale(1, 1)
        monitorLabel.BackgroundTransparency = 1
        monitorLabel.Text = "CAM 01  /  NORMAL"
        monitorLabel.TextColor3 = Color3.fromRGB(95, 255, 160)
        monitorLabel.Font = Enum.Font.Code
        monitorLabel.TextScaled = true
        monitorLabel.Parent = monitorGui
        desk:SetAttribute("Prop", true)
    elseif room.Id == "security_office" then
        makePart(model, "Desk", Vector3.new(10, 3, 3), Vector3.new(x, 2, -4), Color3.fromRGB(75, 53, 39), Enum.Material.Wood)
        local chair = makePart(model, "OfficeChair", Vector3.new(2, 3, 2), Vector3.new(x, 2, 1), Color3.fromRGB(25, 31, 40), Enum.Material.Metal)
        chair:SetAttribute("NormalProp", true)
        chair:SetAttribute("NormalPosition", chair.Position)

        local cabinet = makePart(model, "FileCabinet", Vector3.new(4, 5, 3), Vector3.new(x + 10, 2.5, -5), Color3.fromRGB(75, 86, 96), Enum.Material.Metal)
        local drawer = makePart(model, "CabinetDrawer", Vector3.new(3.2, 1, 0.25), Vector3.new(x + 10, 2.6, -3.35), Color3.fromRGB(105, 116, 126), Enum.Material.Metal)
        drawer:SetAttribute("NormalPosition", drawer.Position)
        cabinet:SetAttribute("Prop", true)
    else
        makePart(model, "ReceptionDesk", Vector3.new(12, 3, 3), Vector3.new(x, 2, -4), Color3.fromRGB(75, 53, 39), Enum.Material.Wood)
        local badge = makePart(model, "VisitorBadgeBoard", Vector3.new(5, 4, 0.5), Vector3.new(x, 4, -13.8), Color3.fromRGB(28, 63, 90), Enum.Material.Metal)
        badge:SetAttribute("NormalText", "VISITOR  /  APPROVED")
        local badgeGui = Instance.new("SurfaceGui")
        badgeGui.Face = Enum.NormalId.Back
        badgeGui.CanvasSize = Vector2.new(500, 300)
        badgeGui.Parent = badge
        local badgeLabel = Instance.new("TextLabel")
        badgeLabel.Name = "Display"
        badgeLabel.Size = UDim2.fromScale(1, 1)
        badgeLabel.BackgroundTransparency = 1
        badgeLabel.Text = badge:GetAttribute("NormalText")
        badgeLabel.TextColor3 = Color3.fromRGB(255, 255, 255)
        badgeLabel.Font = Enum.Font.GothamBold
        badgeLabel.TextScaled = true
        badgeLabel.Parent = badgeGui

        local entryLight = makePart(model, "EntryStatusLight", Vector3.new(1.2, 1.2, 1.2), Vector3.new(x + 10, 5, -5), Color3.fromRGB(70, 255, 120), Enum.Material.Neon)
        entryLight.Shape = Enum.PartType.Ball
    end
end

function FacilityBuilder.Build()
    local existing = workspace:FindFirstChild("NightShiftFacility")
    if existing then
        existing:Destroy()
    end

    local root = Instance.new("Folder")
    root.Name = "NightShiftFacility"
    root.Parent = workspace

    for _, room in ipairs(ROOM_LAYOUT) do
        buildRoom(root, room)
    end

    local spawn = Instance.new("SpawnLocation")
    spawn.Name = "ShiftSpawn"
    spawn.Size = Vector3.new(8, 1, 8)
    spawn.Position = Vector3.new(0, 1, 25)
    spawn.Anchored = true
    spawn.Neutral = true
    spawn.Duration = 0
    spawn.Parent = root

    makePart(root, "Walkway", Vector3.new(86, 1, 8), Vector3.new(0, -0.1, 25), Color3.fromRGB(40, 48, 57), Enum.Material.Concrete)
    return root
end

local function setHidden(part, hidden)
    if not part then
        return
    end
    part.Transparency = hidden and 1 or 0
    part.CanCollide = not hidden
    local gui = part:FindFirstChildWhichIsA("SurfaceGui")
    if gui then
        gui.Enabled = not hidden
    end
end

function FacilityBuilder.ApplyAnomalies(anomalyIds)
    local active = {}
    for _, anomalyId in ipairs(anomalyIds or {}) do
        active[anomalyId] = true
    end

    local root = workspace:FindFirstChild("NightShiftFacility")
    if not root then
        return
    end

    local control = root:FindFirstChild("control_room")
    local security = root:FindFirstChild("security_office")
    local entrance = root:FindFirstChild("entrance")

    if control then
        local clock = control:FindFirstChild("WallClock")
        local clockGui = clock and clock:FindFirstChildWhichIsA("SurfaceGui")
        local clockDisplay = clockGui and clockGui:FindFirstChild("Display")
        setHidden(clock, active.clock_missing == true)
        if clockDisplay then
            clockDisplay.Text = active.clock_wrong_time and "SHIFT TIME  09:47" or clock:GetAttribute("NormalText")
        end

        local monitor = control:FindFirstChild("CameraMonitor")
        local monitorGui = monitor and monitor:FindFirstChildWhichIsA("SurfaceGui")
        local monitorDisplay = monitorGui and monitorGui:FindFirstChild("Display")
        if monitorDisplay then
            monitorDisplay.Text = active.monitor_offline and "CAM 01  /  SIGNAL LOST" or "CAM 01  /  NORMAL"
            monitorDisplay.TextColor3 = active.monitor_offline and Color3.fromRGB(255, 90, 90) or Color3.fromRGB(95, 255, 160)
        end

        local ceilingLight = control:FindFirstChild("CeilingLight")
        setHidden(ceilingLight, active.ceiling_light_off == true)
    end

    if security then
        local chair = security:FindFirstChild("OfficeChair")
        if chair then
            setHidden(chair, active.chair_missing == true)
            local normalPosition = chair:GetAttribute("NormalPosition")
            if normalPosition then
                chair.Position = active.chair_moved and normalPosition + Vector3.new(3, 0, 0) or normalPosition
            end
        end

        local drawer = security:FindFirstChild("CabinetDrawer")
        if drawer then
            local normalPosition = drawer:GetAttribute("NormalPosition")
            if normalPosition then
                drawer.Position = active.cabinet_open and normalPosition + Vector3.new(0, 0, 1.2) or normalPosition
            end
        end
    end

    if entrance then
        local badge = entrance:FindFirstChild("VisitorBadgeBoard")
        local badgeGui = badge and badge:FindFirstChildWhichIsA("SurfaceGui")
        local badgeDisplay = badgeGui and badgeGui:FindFirstChild("Display")
        setHidden(badge, active.badge_missing == true)
        if badgeDisplay then
            badgeDisplay.Text = active.visitor_wrong_badge and "VISITOR  /  REVOKED" or badge:GetAttribute("NormalText")
            badgeDisplay.TextColor3 = active.visitor_wrong_badge and Color3.fromRGB(255, 90, 90) or Color3.fromRGB(255, 255, 255)
        end

        local entryLight = entrance:FindFirstChild("EntryStatusLight")
        if entryLight then
            entryLight.Color = active.entry_light_red and Color3.fromRGB(255, 55, 55) or Color3.fromRGB(70, 255, 120)
        end
    end
end

function FacilityBuilder.ApplyAnomaly(anomalyId)
    if anomalyId and anomalyId ~= "" then
        FacilityBuilder.ApplyAnomalies({ anomalyId })
    else
        FacilityBuilder.ApplyAnomalies({})
    end
end

return FacilityBuilder
