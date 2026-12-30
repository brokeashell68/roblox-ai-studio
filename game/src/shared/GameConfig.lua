-- Shared configuration for the first cooperative expedition slice.
local GameConfig = {
    GameName = "Expedition Recovery",
    Version = "0.1.0",
    MaxCrewSize = 4,
    DepartureFadeSeconds = 1.25,
    ArrivalSequenceSeconds = 1.6,
    ContractId = "sunken_station_relay",
    ContractName = "SUNKEN STATION: RESTORE THE RELAY",
    ObjectiveName = "Restore the station relay",
}
return table.freeze(GameConfig)
