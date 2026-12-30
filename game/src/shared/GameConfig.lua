-- Shared tuning values. Server code remains authoritative for round state and scoring.
local GameConfig = {
    GameName = "Night Shift: Signal Desk",
    Version = "0.2.0",
    RoundDurationSeconds = 180,
    AnomaliesPerRound = 2,
    IntermissionSeconds = 8,
    DebriefSeconds = 10,
    MaxMistakes = 3,
    ReportCooldownSeconds = 1.5,
}

return table.freeze(GameConfig)
