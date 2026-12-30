-- Server-only anomaly definitions. Never replicate this catalog to clients.
local AnomalyCatalog = {
    {
        Id = "clock_wrong_time",
        RoomId = "control_room",
        Category = "ObjectState",
        PublicHint = "One display may not agree with the shift log.",
    },
    {
        Id = "clock_missing",
        RoomId = "control_room",
        Category = "VisualChange",
        PublicHint = "Check whether every wall fixture is still present.",
    },
    {
        Id = "monitor_offline",
        RoomId = "control_room",
        Category = "ObjectState",
        PublicHint = "One of the control room feeds may be unavailable.",
    },
    {
        Id = "ceiling_light_off",
        RoomId = "control_room",
        Category = "VisualChange",
        PublicHint = "Check the lighting in the control room.",
    },
    {
        Id = "chair_missing",
        RoomId = "security_office",
        Category = "VisualChange",
        PublicHint = "The security office layout looks different from the standard setup.",
    },
    {
        Id = "chair_moved",
        RoomId = "security_office",
        Category = "VisualChange",
        PublicHint = "An object in the security office may have shifted.",
    },
    {
        Id = "cabinet_open",
        RoomId = "security_office",
        Category = "ObjectState",
        PublicHint = "Check whether storage in the security office is secure.",
    },
    {
        Id = "visitor_wrong_badge",
        RoomId = "entrance",
        Category = "SuspiciousVisitor",
        PublicHint = "A visitor's access status may be suspicious.",
    },
    {
        Id = "badge_missing",
        RoomId = "entrance",
        Category = "VisualChange",
        PublicHint = "A visitor credential may be missing.",
    },
    {
        Id = "entry_light_red",
        RoomId = "entrance",
        Category = "ObjectState",
        PublicHint = "The entrance status indicator may be showing the wrong state.",
    },
}

return table.freeze(AnomalyCatalog)
