"""One optional, read-only snapshot for an already paired rosary."""

from homeassistant.components.button import ButtonEntity
from homeassistant.helpers.device_registry import DeviceInfo

from .coordinator import DOMAIN

PARALLEL_UPDATES = 0


async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities([Refresh(entry)])


class Refresh(ButtonEntity):
    _attr_has_entity_name = True
    _attr_translation_key = "refresh"
    _attr_icon = "mdi:refresh"

    def __init__(self, entry):
        self.rosary = entry.runtime_data
        self._attr_device_info = DeviceInfo(identifiers={(DOMAIN, entry.unique_id)})
        self._attr_unique_id = f"{entry.unique_id}_refresh"

    async def async_press(self):
        self.rosary.refresh()
