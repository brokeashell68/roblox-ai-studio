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
    gui.Face = Enum.NormalId.Front
    gui.CanvasSize = Vector2.new(600, 160)
    gui.Parent = board

    local label = Instance.new("TextLabel")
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
    addSign(model, room.Label, Vector3.new(x, 7, -14.35), Vector3.new(16, 3, 0.5))

    if room.Id == "control_room" then
        local desk = makePart(model, "ControlDesk", Vector3.new(12, 3, 3), Vector3.new(x, 2, -3), Color3.fromRGB(75, 53, 39), Enum.Material.Wood)
        local clock = makePart(model, "WallClock", Vector3.new(5, 3, 0.4), Vector3.new(x, 6, -14.1), Color3.fromRGB(12, 18, 24), Enum.Material.Metal)
        clock:SetAttribute("NormalText", "SHIFT TIME  02:15")
        local clockGui = Instance.new("SurfaceGui")
        clockGui.Face = Enum.NormalId.Front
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
        desk:SetAttribute("Prop", true)
    elseif room.Id == "security_office" then
        makePart(model, "Desk", Vector3.new(10, 3, 3), Vector3.new(x, 2, -4), Color3.fromRGB(75, 53, 39), Enum.Material.Wood)
        local chair = makePart(model, "OfficeChair", Vector3.new(2, 3, 2), Vector3.new(x, 2, 1), Color3.fromRGB(25, 31, 40), Enum.Material.Metal)
        chair:SetAttribute("NormalProp", true)
    else
        makePart(model, "ReceptionDesk", Vector3.new(12, 3, 3), Vector3.new(x, 2, -4), Color3.fromRGB(75, 53, 39), Enum.Material.Wood)
        local badge = makePart(model, "VisitorBadgeBoard", Vector3.new(5, 4, 0.5), Vector3.new(x, 4, -13.8), Color3.fromRGB(28, 63, 90), Enum.Material.Metal)
        badge:SetAttribute("NormalText", "VISITOR  /  APPROVED")
        local badgeGui = Instance.new("SurfaceGui")
        badgeGui.Face = Enum.NormalId.Front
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

function FacilityBuilder.ApplyAnomaly(anomalyId)
    local root = workspace:FindFirstChild("NightShiftFacility")
    if not root then
        return
    end

    local control = root:FindFirstChild("control_room")
    local security = root:FindFirstChild("security_office")
    local entrance = root:FindFirstChild("entrance")

    if control then
        local clock = control:FindFirstChild("WallClock")
        local display = clock and clock:FindFirstChildWhichIsA("SurfaceGui") and clock:FindFirstChildWhichIsA("SurfaceGui"):FindFirstChild("Display")
        if display then
            display.Text = anomalyId == "clock_wrong_time" and "SHIFT TIME  09:47" or clock:GetAttribute("NormalText")
        end
    end

    if security then
        local chair = security:FindFirstChild("OfficeChair")
        if chair then
            chair.Transparency = anomalyId == "chair_missing" and 1 or 0
            chair.CanCollide = anomalyId ~= "chair_missing"
        end
    end

    if entrance then
        local badge = entrance:FindFirstChild("VisitorBadgeBoard")
        local gui = badge and badge:FindFirstChildWhichIsA("SurfaceGui")
        local display = gui and gui:FindFirstChild("Display")
        if display then
            display.Text = anomalyId == "visitor_wrong_badge" and "VISITOR  /  REVOKED" or badge:GetAttribute("NormalText")
            display.TextColor3 = anomalyId == "visitor_wrong_badge" and Color3.fromRGB(255, 90, 90) or Color3.fromRGB(255, 255, 255)
        end
    end
end

return FacilityBuilder
