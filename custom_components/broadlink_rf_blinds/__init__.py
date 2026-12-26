"""One config entry per RF channel."""
from homeassistant.const import Platform

DOMAIN = "broadlink_rf_blinds"
PLATFORMS = [Platform.COVER, Platform.BUTTON, Platform.SWITCH]


async def async_setup_entry(hass, entry):
    from .cover import TimedBlind

    entry.runtime_data = TimedBlind(hass, entry)
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass, entry):
    if entry.runtime_data.busy:
        return False
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
