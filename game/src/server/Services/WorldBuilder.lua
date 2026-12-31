-- Native-part world builder for the stylised first expedition slice.
local Lighting = game:GetService("Lighting")
local WorldBuilder = {}

local C = {
    deep = Color3.fromRGB(12, 22, 34), wall = Color3.fromRGB(27, 43, 57),
    panel = Color3.fromRGB(39, 61, 76), metal = Color3.fromRGB(67, 91, 105),
    pale = Color3.fromRGB(177, 204, 211), cyan = Color3.fromRGB(66, 219, 220),
    amber = Color3.fromRGB(255, 177, 84), water = Color3.fromRGB(18, 95, 119),
}

local function part(parent, name, size, cf, color, material, transparency)
    local p = Instance.new("Part")
    p.Name, p.Size, p.CFrame = name, size, cf
    p.Anchored, p.TopSurface, p.BottomSurface = true, Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
    p.Color, p.Material, p.Transparency = color, material or Enum.Material.Metal, transparency or 0
    p.Parent = parent
    return p
end

local function light(parent, color, brightness, range)
    local l = Instance.new("PointLight")
    l.Color, l.Brightness, l.Range, l.Shadows = color, brightness, range, true
    l.Parent = parent
end

local function fixture(parent, name, position, size, color, brightness, range)
    local housing = part(parent, name .. "Housing", size + Vector3.new(0.8, 0.35, 0.8),
        CFrame.new(position + Vector3.new(0, -0.25, 0)), C.metal, Enum.Material.Metal)
    local diffuser = part(parent, name, size, CFrame.new(position), color, Enum.Material.Neon)
    light(diffuser, color, brightness, range)
    return housing, diffuser
end

local function supplyCrate(parent, name, center, accent)
    local model = Instance.new("Model")
    model.Name, model.Parent = name, parent
    part(model, "CrateBody", Vector3.new(8, 5, 7), CFrame.new(center + Vector3.new(0, 2.5, 0)), C.panel, Enum.Material.DiamondPlate)
    part(model, "CrateLid", Vector3.new(8.5, 0.55, 7.5), CFrame.new(center + Vector3.new(0, 5.25, 0)), C.metal, Enum.Material.Metal)
    for _, x in ipairs({ -3.55, 3.55 }) do
        for _, z in ipairs({ -3.05, 3.05 }) do
            part(model, "CrateCorner", Vector3.new(0.45, 5.3, 0.45),
                CFrame.new(center + Vector3.new(x, 2.65, z)), C.metal, Enum.Material.Metal)
        end
    end
    part(model, "CrateIDPlate", Vector3.new(3.8, 1.15, 0.16),
        CFrame.new(center + Vector3.new(0, 3.2, 3.58)), C.deep, Enum.Material.Metal)
    local stripe = part(model, "CrateSafetyStripe", Vector3.new(7.8, 0.28, 0.12),
        CFrame.new(center + Vector3.new(0, 1.15, 3.58)), accent, Enum.Material.Neon)
    stripe.CanCollide = false
    local lamp = part(model, "CrateStatusLamp", Vector3.new(0.55, 0.25, 0.55),
        CFrame.new(center + Vector3.new(3.1, 5.7, -2.7)), accent, Enum.Material.Neon)
    light(lamp, accent, 0.45, 10)
    return model
end

local function equipmentLocker(parent, name, center, accent)
    local model = Instance.new("Model")
    model.Name, model.Parent = name, parent
    part(model, "LockerShell", Vector3.new(5, 8, 3), CFrame.new(center + Vector3.new(0, 4, 0)), C.metal, Enum.Material.DiamondPlate)
    part(model, "LockerDoor", Vector3.new(4.45, 7.25, 0.18),
        CFrame.new(center + Vector3.new(0, 4, 1.6)), C.panel, Enum.Material.Metal)
    part(model, "LockerHandle", Vector3.new(0.18, 1.1, 0.22),
        CFrame.new(center + Vector3.new(1.65, 4, 1.74)), C.pale, Enum.Material.Metal)
    local status = part(model, "LockerStatus", Vector3.new(0.45, 0.22, 0.18),
        CFrame.new(center + Vector3.new(-1.65, 7.15, 1.72)), accent, Enum.Material.Neon)
    light(status, accent, 0.35, 8)
    return model
end

local function wallConsole(parent, name, cf, width, height, accent)
    local body = part(parent, name .. "Housing", Vector3.new(width, height, 1.1), cf, C.metal, Enum.Material.DiamondPlate)
    local screen = part(parent, name .. "Display", Vector3.new(width - 0.8, height - 0.8, 0.12),
        cf * CFrame.new(0, 0, -0.62), C.deep, Enum.Material.SmoothPlastic)
    local status = part(parent, name .. "Status", Vector3.new(0.22, height - 1, 0.16),
        cf * CFrame.new(-width / 2 + 0.42, 0, -0.72), accent, Enum.Material.Neon)
    light(status, accent, 0.45, 9)
    return body, screen
end

local function floorMark(parent, name, cf, size, color)
    local mark = part(parent, name, size, cf, color, Enum.Material.Neon)
    mark.CanCollide = false
    return mark
end

local function sign(parent, name, text, size, cf, color)
    local p = part(parent, name, size, cf, C.deep)
    local gui = Instance.new("SurfaceGui")
    gui.Face, gui.CanvasSize, gui.LightInfluence = Enum.NormalId.Front, Vector2.new(900, 260), 0
    gui.Parent = p
    local label = Instance.new("TextLabel")
    label.Size, label.BackgroundTransparency = UDim2.fromScale(1, 1), 1
    label.Text, label.TextColor3 = text, color or C.pale
    label.Font, label.TextScaled = Enum.Font.GothamBold, true
    label.Parent = gui
    return p
end

local function prompt(parent, name, action, object, distance)
    local p = Instance.new("ProximityPrompt")
    p.Name, p.ActionText, p.ObjectText = name, action, object
    p.HoldDuration, p.MaxActivationDistance, p.RequiresLineOfSight = 0.35, distance or 10, false
    p.Parent = parent
    return p
end

local function buildPod(parent, center, name, promptsEnabled)
    local model = Instance.new("Model")
    model.Name, model.Parent = name, parent
    local function make(n, s, offset, color, material, transparency)
        return part(model, n, s, CFrame.new(center + offset), color, material, transparency)
    end
    make("PodFloor", Vector3.new(18, 1, 15), Vector3.new(0, 0, 0), C.metal, Enum.Material.DiamondPlate)
    make("LeftHull", Vector3.new(1, 8, 15), Vector3.new(-9, 4, 0), C.wall)
    make("RightHull", Vector3.new(1, 8, 15), Vector3.new(9, 4, 0), C.wall)
    make("RearHull", Vector3.new(18, 8, 1), Vector3.new(0, 4, -7), C.panel)
    make("RoofRib", Vector3.new(18, 0.7, 1), Vector3.new(0, 8, 0), C.metal)
    make("CockpitGlass", Vector3.new(13, 4, 0.35), Vector3.new(0, 5, 7.1), C.cyan, Enum.Material.Glass, 0.38)
    make("Console", Vector3.new(10, 1.2, 2), Vector3.new(0, 2.2, 4.8), C.deep)
    local status = make("PodStatusLight", Vector3.new(2, 0.25, 0.25), Vector3.new(0, 3.1, 4.7), C.cyan, Enum.Material.Neon)
    light(status, C.cyan, 1.3, 18)
    -- External thruster bells and luminous service strips give the transport pod
    -- a recognisable vehicle silhouette from the dock and during arrival.
    for _, x in ipairs({ -5.8, 5.8 }) do
        local nozzle = part(model, "RearThruster", Vector3.new(2.8, 2.8, 1.8),
            CFrame.new(center + Vector3.new(x, 3.2, -7.9)) * CFrame.Angles(0, math.rad(90), 0),
            C.deep, Enum.Material.Metal)
        nozzle.Shape = Enum.PartType.Cylinder
        local exhaust = part(model, "ThrusterGlow", Vector3.new(0.35, 1.7, 1.7),
            CFrame.new(center + Vector3.new(x, 3.2, -8.85)) * CFrame.Angles(0, math.rad(90), 0),
            C.cyan, Enum.Material.Neon)
        exhaust.Shape = Enum.PartType.Cylinder
        light(exhaust, C.cyan, 0.8, 16)
    end
    for _, x in ipairs({ -9.55, 9.55 }) do
        make("HullServiceStrip", Vector3.new(0.12, 0.35, 10), Vector3.new(x, 5.2, 0),
            C.cyan, Enum.Material.Neon)
    end
    make("LowerKeel", Vector3.new(8, 0.8, 10), Vector3.new(0, -0.9, -0.5), C.panel, Enum.Material.DiamondPlate)
    local seats = {}
    for i, x in ipairs({ -5.5, -1.8, 1.8, 5.5 }) do
        local seat = Instance.new("Seat")
        seat.Name, seat.Size = "CrewSeat" .. i, Vector3.new(2.4, 1, 2.4)
        seat.CFrame, seat.Anchored = CFrame.new(center + Vector3.new(x, 2, -2.2)), true
        seat.Color, seat.Material, seat.Parent = C.panel, Enum.Material.Metal, model
        part(model, "SeatBack" .. i, Vector3.new(2.4, 2.2, 0.5), CFrame.new(center + Vector3.new(x, 3.5, -3.25)), C.wall)
        if promptsEnabled then prompt(seat, "EnterPodSeat", "Sit", "Crew pod", 9) end
        table.insert(seats, seat)
    end
    local door = make("HatchDoor", Vector3.new(12, 7, 0.7), Vector3.new(0, 3.6, 7.7), C.metal)
    door:SetAttribute("ClosedCFrame", door.CFrame)
    local trim = make("HatchTrim", Vector3.new(13, 0.35, 0.9), Vector3.new(0, 7.2, 7.65), C.amber, Enum.Material.Neon)
    light(trim, C.amber, 0.8, 12)
    return model, seats, door
end

local function buildHQ(root)
    local hub = Instance.new("Model")
    hub.Name, hub.Parent = "Headquarters", root
    part(hub, "MainFloor", Vector3.new(150, 2, 120), CFrame.new(0, -1, 0), C.deep, Enum.Material.Slate)
    part(hub, "BackWall", Vector3.new(150, 24, 2), CFrame.new(0, 11, -60), C.wall)
    part(hub, "LeftWall", Vector3.new(2, 24, 120), CFrame.new(-75, 11, 0), C.wall)
    part(hub, "RightWall", Vector3.new(2, 24, 120), CFrame.new(75, 11, 0), C.wall)
    part(hub, "RoofBeamA", Vector3.new(150, 2, 3), CFrame.new(0, 22, -35), C.panel)
    part(hub, "RoofBeamB", Vector3.new(150, 2, 3), CFrame.new(0, 22, 35), C.panel)
    part(hub, "CeilingShell", Vector3.new(150, 1, 120), CFrame.new(0, 23.5, 0), C.deep, Enum.Material.Metal)
    for _, x in ipairs({ -70, -35, 0, 35, 70 }) do
        part(hub, "StructuralColumn", Vector3.new(1.6, 22, 2.4), CFrame.new(x, 10, -56), C.metal)
        part(hub, "ColumnFoot", Vector3.new(3, 1.2, 3.2), CFrame.new(x, 0.2, -56), C.panel, Enum.Material.DiamondPlate)
    end
    -- Warm industrial ceiling fixtures make the operations hub readable without
    -- losing its cool, deep-sea recovery-station atmosphere.
    for _, x in ipairs({ -48, 0, 48 }) do
        for _, z in ipairs({ -38, 0, 38 }) do
            fixture(hub, "HQOverheadLamp", Vector3.new(x, 19.2, z),
                Vector3.new(9, 0.25, 2.2), Color3.fromRGB(255, 220, 180), 2.2, 44)
        end
    end
    for _, z in ipairs({ -28, 0, 28 }) do
        local sconce = part(hub, "AmberWallSconce", Vector3.new(0.35, 2.4, 4),
            CFrame.new(-73.6, 12, z), C.amber, Enum.Material.Neon)
        light(sconce, C.amber, 1.1, 28)
    end
    sign(hub, "HeadquartersSign", "RECOVERY OPERATIONS  /  HQ", Vector3.new(36, 8, 0.8), CFrame.new(0, 15, -58.7), C.cyan)
    local board = sign(hub, "ContractBoard", "EXPEDITION BOARD  /  SUNKEN STATION", Vector3.new(25, 12, 1), CFrame.new(-43, 8, -54), C.amber)
    local boardPrompt = prompt(board, "ContractBoardPrompt", "Review contract", "Expedition board", 12)
    wallConsole(hub, "OperationsConsole", CFrame.new(43, 10, -57.8), 24, 8, C.cyan)
    wallConsole(hub, "DispatchConsole", CFrame.new(-4, 8, -57.8), 16, 5, C.amber)
    part(hub, "BriefingTable", Vector3.new(18, 2, 8), CFrame.new(-43, 2, -34), C.metal, Enum.Material.DiamondPlate)
    -- A practical crew-prep corner and a small common area give HQ a purpose
    -- between expeditions, beyond being a spawn room and contract terminal.
    for index, z in ipairs({ -18, -8, 2, 12 }) do
        equipmentLocker(hub, "CrewEquipmentLocker" .. index, Vector3.new(-65, 0, z),
            index % 2 == 0 and C.cyan or C.amber)
    end
    sign(hub, "TheatreMapDisplay", "ACTIVE THEATRE  /  SUNKEN STATION  /  SECTOR 04",
        Vector3.new(22, 9, 0.8), CFrame.new(73.7, 13, 18) * CFrame.Angles(0, math.rad(90), 0), C.cyan)
    part(hub, "CommonsFloorMat", Vector3.new(22, 0.18, 22), CFrame.new(62, 0.12, -22), C.deep, Enum.Material.Fabric)
    part(hub, "CommonsBenchSeat", Vector3.new(3, 1, 16), CFrame.new(64, 1.1, -22), C.panel, Enum.Material.Fabric)
    part(hub, "CommonsBenchBack", Vector3.new(1, 4, 16), CFrame.new(66, 3, -22), C.metal, Enum.Material.Metal)
    for _, z in ipairs({ -30, -14 }) do
        part(hub, "CommonsBenchArm", Vector3.new(3, 2, 1), CFrame.new(64, 2, z), C.metal, Enum.Material.Metal)
    end
    for _, x in ipairs({ 20, 26, 50, 56 }) do
        floorMark(hub, "DockLaneMark", CFrame.new(x, 0.025, 20), Vector3.new(0.28, 0.04, 26), C.cyan)
    end
    floorMark(hub, "HQWalkwayLeft", CFrame.new(-12, 0.025, 18), Vector3.new(0.22, 0.04, 54), C.amber)
    floorMark(hub, "HQWalkwayRight", CFrame.new(12, 0.025, 18), Vector3.new(0.22, 0.04, 54), C.amber)
    part(hub, "PodDock", Vector3.new(36, 2, 34), CFrame.new(38, 0, 20), C.panel, Enum.Material.DiamondPlate)
    local beacon = part(hub, "DockBeacon", Vector3.new(2, 5, 2), CFrame.new(38, 4, 0), C.amber, Enum.Material.Neon)
    light(beacon, C.amber, 1.5, 26)
    local pod, seats = buildPod(hub, Vector3.new(38, 2, 20), "DeparturePod", true)
    local spawn = Instance.new("SpawnLocation")
    spawn.Name, spawn.Size, spawn.CFrame = "HQSpawn", Vector3.new(8, 1, 8), CFrame.new(0, 2, 42)
    spawn.Anchored, spawn.Neutral, spawn.Transparency = true, true, 1
    spawn.Parent = hub
    return { model = hub, seats = seats, spawn = spawn, pod = pod, boardPrompt = boardPrompt }
end

local function buildStation(root)
    local station = Instance.new("Model")
    station.Name, station.Parent = "SunkenStation", root
    local o = Vector3.new(650, 0, 0)
    part(station, "StationFloor", Vector3.new(120, 2, 100), CFrame.new(o + Vector3.new(0, -1, 0)), C.deep, Enum.Material.Concrete)
    part(station, "RearBulkhead", Vector3.new(120, 20, 2), CFrame.new(o + Vector3.new(0, 9, -50)), C.wall)
    part(station, "LeftBulkhead", Vector3.new(2, 20, 100), CFrame.new(o + Vector3.new(-60, 9, 0)), C.wall)
    part(station, "RightBulkhead", Vector3.new(2, 20, 100), CFrame.new(o + Vector3.new(60, 9, 0)), C.wall)
    part(station, "CeilingRib1", Vector3.new(120, 1, 2), CFrame.new(o + Vector3.new(0, 18, -25)), C.metal)
    part(station, "CeilingRib2", Vector3.new(120, 1, 2), CFrame.new(o + Vector3.new(0, 18, 25)), C.metal)
    part(station, "CeilingShell", Vector3.new(120, 1, 100), CFrame.new(o + Vector3.new(0, 19.5, 0)), C.deep, Enum.Material.Metal)
    for _, z in ipairs({ -44, -22, 0, 22, 44 }) do
        for _, x in ipairs({ -57.5, 57.5 }) do
            part(station, "BulkheadRib", Vector3.new(1.2, 18, 2), CFrame.new(o + Vector3.new(x, 8, z)), C.metal)
            part(station, "BulkheadFoot", Vector3.new(2.4, 1, 3), CFrame.new(o + Vector3.new(x, 0.15, z)), C.panel, Enum.Material.DiamondPlate)
        end
    end
    for _, x in ipairs({ -42, -14, 14, 42 }) do
        local lamp = part(station, "CyanStripLight", Vector3.new(12, 0.3, 0.8), CFrame.new(o + Vector3.new(x, 17, 0)), C.cyan, Enum.Material.Neon)
        light(lamp, C.cyan, 1.5, 38)
    end
    -- Emergency bulkhead lamps add local pools of light along the flooded
    -- station's side corridors, with amber used as a warning/accent colour.
    for _, x in ipairs({ -58.6, 58.6 }) do
        for _, z in ipairs({ -30, 0, 30 }) do
            local emergency = part(station, "EmergencyBulkheadLamp", Vector3.new(0.3, 2.2, 4),
                CFrame.new(o + Vector3.new(x, 11, z)), C.amber, Enum.Material.Neon)
            light(emergency, C.amber, 1.4, 32)
        end
    end
    sign(station, "StationSign", "SUNKEN STATION  /  SECTOR 04", Vector3.new(30, 6, 0.6), CFrame.new(o + Vector3.new(0, 14, -48.7)), C.amber)
    wallConsole(station, "RelayStatusConsole", CFrame.new(o + Vector3.new(-42, 8, -48.5)), 18, 7, C.cyan)
    wallConsole(station, "FloodControlConsole", CFrame.new(o + Vector3.new(42, 8, -48.5)), 18, 7, C.amber)
    for _, x in ipairs({ -54, 54 }) do
        floorMark(station, "CorridorGuideMark", CFrame.new(o + Vector3.new(x, 0.025, 0)), Vector3.new(0.24, 0.04, 84), C.cyan)
    end
    for _, z in ipairs({ -44, 44 }) do
        floorMark(station, "HazardBoundaryMark", CFrame.new(o + Vector3.new(0, 0.03, z)), Vector3.new(104, 0.05, 0.32), C.amber)
    end
    -- Pipe runs, brackets and recoverable freight make the station feel like
    -- an abandoned working facility instead of an empty test arena.
    for _, x in ipairs({ -56, 56 }) do
        local pipe = part(station, "WallUtilityPipe", Vector3.new(100, 1.25, 1.25),
            CFrame.new(o + Vector3.new(x, 15.4, 0)) * CFrame.Angles(0, math.rad(90), 0),
            C.metal, Enum.Material.Metal)
        pipe.Shape = Enum.PartType.Cylinder
        for _, z in ipairs({ -40, -20, 0, 20, 40 }) do
            part(station, "PipeBracket", Vector3.new(2, 0.45, 2.2),
                CFrame.new(o + Vector3.new(x, 15.4, z)), C.panel, Enum.Material.DiamondPlate)
        end
    end
    supplyCrate(station, "SealedSalvageCrateA", o + Vector3.new(-43, 0, -38), C.amber)
    supplyCrate(station, "SealedSalvageCrateB", o + Vector3.new(43, 0, -38), C.cyan)
    supplyCrate(station, "SealedSalvageCrateC", o + Vector3.new(-43, 0, 38), C.cyan)
    supplyCrate(station, "SealedSalvageCrateD", o + Vector3.new(43, 0, 38), C.amber)
    for _, x in ipairs({ -43, 43 }) do
        part(station, "FreightRackBase", Vector3.new(11, 0.7, 9),
            CFrame.new(o + Vector3.new(x, 0.35, -38)), C.metal, Enum.Material.DiamondPlate)
    end
    for _, x in ipairs({ -38, 38 }) do
        local water = part(station, "FloodWater", Vector3.new(24, 0.35, 54), CFrame.new(o + Vector3.new(x, 0.15, 4)), C.water, Enum.Material.Glass, 0.24)
        water.CanCollide = false
    end
    local pod, arrivalSeats, arrivalDoor = buildPod(station, o + Vector3.new(-35, 2, 25), "ArrivalPod", false)
    part(station, "RelayGeneratorBase", Vector3.new(14, 2, 12), CFrame.new(o + Vector3.new(27, 0, -18)), C.metal, Enum.Material.DiamondPlate)
    part(station, "RelayPlinth", Vector3.new(9, 1, 9), CFrame.new(o + Vector3.new(27, 1.4, -18)), C.panel, Enum.Material.Metal)
    local relayFrame = Instance.new("Model")
    relayFrame.Name, relayFrame.Parent = "RelayAssembly", station
    for _, x in ipairs({ -3.2, 3.2 }) do
        for _, z in ipairs({ -3.2, 3.2 }) do
            part(relayFrame, "RelaySupport", Vector3.new(0.65, 8.5, 0.65),
                CFrame.new(o + Vector3.new(27 + x, 5.5, -18 + z)), C.metal, Enum.Material.Metal)
        end
    end
    for _, y in ipairs({ 3.2, 7.8 }) do
        part(relayFrame, "ContainmentRail", Vector3.new(8.5, 0.35, 0.35),
            CFrame.new(o + Vector3.new(27, y, -22.25)), C.cyan, Enum.Material.Neon)
        part(relayFrame, "ContainmentRail", Vector3.new(8.5, 0.35, 0.35),
            CFrame.new(o + Vector3.new(27, y, -13.75)), C.cyan, Enum.Material.Neon)
        part(relayFrame, "ContainmentRail", Vector3.new(0.35, 0.35, 8.5),
            CFrame.new(o + Vector3.new(22.75, y, -18)), C.cyan, Enum.Material.Neon)
        part(relayFrame, "ContainmentRail", Vector3.new(0.35, 0.35, 8.5),
            CFrame.new(o + Vector3.new(31.25, y, -18)), C.cyan, Enum.Material.Neon)
    end
    local relay = part(station, "RelayCore", Vector3.new(3.1, 7, 3.1),
        CFrame.new(o + Vector3.new(27, 5.5, -18)) * CFrame.Angles(0, 0, math.rad(90)), C.amber, Enum.Material.Neon)
    relay.Shape = Enum.PartType.Cylinder
    light(relay, C.amber, 2.4, 34)
    local relayPrompt = prompt(relay, "RestoreRelayPrompt", "Restore power", "Station relay", 12)
    -- A dedicated extraction landing zone gives the final objective a clear,
    -- readable silhouette and a strong destination from across the station.
    local pad = part(station, "ExtractionPad", Vector3.new(24, 0.6, 24),
        CFrame.new(o + Vector3.new(0, 0.2, 39)), C.panel, Enum.Material.DiamondPlate)
    pad.CanCollide = false
    for _, x in ipairs({ -10, 10 }) do
        for _, z in ipairs({ -10, 10 }) do
            local pylon = part(station, "ExtractionPylon", Vector3.new(1.8, 4.5, 1.8),
                CFrame.new(o + Vector3.new(x, 2.5, 39 + z)), C.metal, Enum.Material.Metal)
            local lamp = part(station, "ExtractionPylonLamp", Vector3.new(1.25, 0.25, 1.25),
                CFrame.new(o + Vector3.new(x, 4.9, 39 + z)), C.cyan, Enum.Material.Neon)
            light(lamp, C.cyan, 0.8, 18)
        end
    end
    for _, z in ipairs({ 28.5, 49.5 }) do
        floorMark(station, "ExtractionPadMark", CFrame.new(o + Vector3.new(0, 0.56, z)),
            Vector3.new(18, 0.05, 0.28), C.amber)
    end
    for _, x in ipairs({ -10.5, 10.5 }) do
        floorMark(station, "ExtractionPadMark", CFrame.new(o + Vector3.new(x, 0.56, 39)),
            Vector3.new(0.28, 0.05, 18), C.amber)
    end
    for _, y in ipairs({ 2.4, 5.8 }) do
        part(station, "ExtractionContainmentRail", Vector3.new(9, 0.35, 0.35),
            CFrame.new(o + Vector3.new(0, y, 34.5)), C.cyan, Enum.Material.Neon)
        part(station, "ExtractionContainmentRail", Vector3.new(9, 0.35, 0.35),
            CFrame.new(o + Vector3.new(0, y, 43.5)), C.cyan, Enum.Material.Neon)
        part(station, "ExtractionContainmentRail", Vector3.new(0.35, 0.35, 9),
            CFrame.new(o + Vector3.new(-4.5, y, 39)), C.cyan, Enum.Material.Neon)
        part(station, "ExtractionContainmentRail", Vector3.new(0.35, 0.35, 9),
            CFrame.new(o + Vector3.new(4.5, y, 39)), C.cyan, Enum.Material.Neon)
    end
    local beacon = part(station, "ExtractionBeacon", Vector3.new(3.2, 7, 3.2),
        CFrame.new(o + Vector3.new(0, 4.1, 39)) * CFrame.Angles(0, 0, math.rad(90)),
        C.cyan, Enum.Material.Neon, 0.12)
    beacon.Shape = Enum.PartType.Cylinder
    light(beacon, C.cyan, 2.2, 38)
    local extractionPrompt = prompt(beacon, "ExtractionPrompt", "Extract crew", "Return to headquarters", 12)
    extractionPrompt.Enabled = false
    return {
        model = station, pod = pod, arrivalSeats = arrivalSeats, arrivalDoor = arrivalDoor,
        relay = relay, relayPrompt = relayPrompt, extractionPrompt = extractionPrompt,
        missionSpawn = CFrame.new(o + Vector3.new(-35, 4, 39)),
    }
end

function WorldBuilder.Build()
    local old = workspace:FindFirstChild("ExpeditionWorld")
    if old then old:Destroy() end
    local root = Instance.new("Folder")
    root.Name, root.Parent = "ExpeditionWorld", workspace
    Lighting.ClockTime, Lighting.Brightness = 18.3, 2.5
    Lighting.Ambient = Color3.fromRGB(105, 119, 132)
    Lighting.OutdoorAmbient = Color3.fromRGB(65, 78, 94)
    local atmosphere = Lighting:FindFirstChildOfClass("Atmosphere") or Instance.new("Atmosphere")
    atmosphere.Density, atmosphere.Offset = 0.28, 0.12
    atmosphere.Color, atmosphere.Decay = Color3.fromRGB(159, 191, 205), Color3.fromRGB(30, 49, 68)
    atmosphere.Glare, atmosphere.Haze, atmosphere.Parent = 0.12, 1.3, Lighting
    local grade = Lighting:FindFirstChildOfClass("ColorCorrectionEffect") or Instance.new("ColorCorrectionEffect")
    grade.Brightness, grade.Contrast, grade.Saturation = -0.03, 0.12, -0.08
    grade.TintColor, grade.Parent = Color3.fromRGB(204, 225, 235), Lighting
    return { root = root, headquarters = buildHQ(root), expedition = buildStation(root) }
end

return WorldBuilder
