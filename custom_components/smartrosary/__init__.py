"""Smart Rosary discovery, snapshot persistence and bundled Lovelace card."""

from pathlib import Path

from homeassistant.components import frontend
from homeassistant.components.http import StaticPathConfig
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant
from homeassistant.helpers.storage import Store

from .coordinator import DOMAIN, Rosary

PLATFORMS = (Platform.SENSOR,)
CARD = "/smartrosary/smartrosary-card.js"


async def async_setup(hass: HomeAssistant, config):
    await hass.http.async_register_static_paths(
        [StaticPathConfig("/smartrosary", str(Path(__file__).parent / "www"), False)]
    )
    frontend.add_extra_js_url(hass, CARD + "?v=0.1.0")
    return True


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry):
    runtime = entry.runtime_data = Rosary(hass, entry)
    await runtime.restore()
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    runtime.listen()
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry):
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)


async def async_remove_entry(hass: HomeAssistant, entry: ConfigEntry):
    await Store(hass, 1, f"{DOMAIN}.{entry.entry_id}").async_remove()
