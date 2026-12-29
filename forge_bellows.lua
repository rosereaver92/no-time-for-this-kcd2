local settings = {
    { name = "wh_pl_BlacksmithMaxForgeTemperature", value = 1200 },
    { name = "wh_pl_BlacksmithZoneTemperatureCap", value = 1200 },
    { name = "wh_pl_BlacksmithForgeHeatingSpeed", value = 30000 },
    { name = "wh_pl_BlacksmithForgePowerFactor", value = 30 },
}

local logPrefix = "[NoTimeForThis] "

local function applyFastBellows()
    local developerMode = System.IsDevModeEnable()
    if developerMode ~= true and developerMode ~= 1 then
        System.LogAlways(logPrefix .. "Fast bellows requires -devmode")
        return
    end

    local previousValues = {}
    for index, setting in ipairs(settings) do
        previousValues[index] = tonumber(System.GetCVar(setting.name))
        if previousValues[index] == nil then
            System.LogAlways(logPrefix .. "Fast bellows unavailable: " .. setting.name)
            return
        end
    end

    for index, setting in ipairs(settings) do
        System.SetCVar(setting.name, tostring(setting.value))
        if tonumber(System.GetCVar(setting.name)) ~= setting.value then
            for restoreIndex = 1, index do
                System.SetCVar(settings[restoreIndex].name, tostring(previousValues[restoreIndex]))
            end
            System.LogAlways(logPrefix .. "Fast bellows could not set " .. setting.name)
            return
        end
    end

    System.LogAlways(logPrefix .. "Fast bellows active, workpiece temperature capped at 1200")
end

local observer = { OnGameplayStarted = applyFastBellows }
UIAction.RegisterEventSystemListener(observer, "System", "OnGameplayStarted", "OnGameplayStarted")
