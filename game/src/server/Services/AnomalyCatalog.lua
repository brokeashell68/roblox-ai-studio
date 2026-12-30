-- Server-only anomaly definitions. Never replicate this catalog to clients.
local AnomalyCatalog = {
    {
        Id = "clock_wrong_time",
        RoomId = "control_room",
        Category = "ObjectState",
        PublicHint = "The control room clock does not match the shift log.",
    },
    {
        Id = "chair_missing",
        RoomId = "security_office",
        Category = "VisualChange",
        PublicHint = "The security office layout looks different from the standard setup.",
    },
    {
        Id = "visitor_wrong_badge",
        RoomId = "entrance",
        Category = "SuspiciousVisitor",
        PublicHint = "A visitor at the entrance has a suspicious access status.",
    },
}

return table.freeze(AnomalyCatalog)
