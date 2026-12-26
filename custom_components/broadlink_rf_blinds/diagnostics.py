"""Export flags only, never config or command data."""


async def async_get_config_entry_diagnostics(hass, entry):
    blind = entry.runtime_data
    return {
        "calibrated": blind.timed,
        "busy": blind.busy,
        "command_failed": blind.fault,
        "transmitter_ready": hass.states.is_state(entry.data["remote"], "on"),
    }
