"""Manual synchronization without radio transmission."""
from homeassistant.components.button import ButtonEntity
from homeassistant.helpers.entity import EntityCategory


async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities([Reference(entry, p) for p in (0, 100)])


class Reference(ButtonEntity):
    _attr_has_entity_name = True
    _attr_entity_category = EntityCategory.CONFIG
    _attr_icon = "mdi:map-marker-check"

    def __init__(self, entry, position):
        self.cover = entry.runtime_data
        self.position = position
        self._attr_device_info = self.cover.device_info
        self._attr_unique_id = f"{entry.entry_id}_ref_{position}"
        self._attr_translation_key = f"ref_{position}"

    async def async_press(self):
        await self.cover.reference(self.position)
