-- Data-driven anomaly definitions for the first playable slice.
-- Clients receive only the public description; the server keeps the answer authoritative.
local AnomalyCatalog = {
    {
        Id = "clock_wrong_time",
        RoomId = "control_room",
        Category = "ObjectState",
        PublicHint = "Something in the control room is not as it should be.",
    },
    {
        Id = "chair_missing",
        RoomId = "security_office",
        Category = "VisualChange",
        PublicHint = "Check whether the room matches its normal layout.",
    },
    {
        Id = "visitor_wrong_badge",
        RoomId = "entrance",
        Category = "SuspiciousVisitor",
        PublicHint = "A visitor may not belong here.",
    },
}

return table.freeze(AnomalyCatalog)
