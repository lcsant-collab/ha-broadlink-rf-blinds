"""Per-channel movement lock."""
from homeassistant.components.switch import SwitchEntity
from homeassistant.helpers.restore_state import RestoreEntity


async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities([Vacation(entry)])


class Vacation(SwitchEntity, RestoreEntity):
    _attr_has_entity_name = True
    _attr_should_poll = False
    _attr_translation_key = "vacation"

    def __init__(self, entry):
        self.blind = entry.runtime_data
        self._attr_unique_id = entry.entry_id + "_vacation"
        self._attr_device_info = self.blind.device_info

    async def async_added_to_hass(self):
        await super().async_added_to_hass()
        previous = await self.async_get_last_state()
        self.blind.vacation = previous is not None and previous.state != "off"

    @property
    def is_on(self):
        return self.blind.vacation

    async def async_turn_on(self, **kwargs):
        self.blind.vacation = True
        self.async_write_ha_state()

    async def async_turn_off(self, **kwargs):
        self.blind.vacation = False
        self.async_write_ha_state()

    async def async_will_remove_from_hass(self):
        self.blind.vacation = None
        await super().async_will_remove_from_hass()
