"""Smart Rosary discovery, snapshot persistence and bundled Lovelace card."""

from pathlib import Path

from homeassistant.components import frontend
from homeassistant.components.http import StaticPathConfig
from homeassistant.components.lovelace import LOVELACE_DATA
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant
from homeassistant.helpers.storage import Store

from .coordinator import DOMAIN, Rosary

PLATFORMS = (
    Platform.SENSOR,
    Platform.BUTTON,
)
CARD = "/smartrosary/smartrosary-card.js"


async def register_card(hass):
    """Keep the bundled card discoverable in the standard Lovelace card picker."""
    url = CARD + "?v=0.2.2"
    lovelace = hass.data.get(LOVELACE_DATA)
    if not lovelace or lovelace.resource_mode != "storage":
        frontend.add_extra_js_url(hass, url)
        return
    resources = lovelace.resources
    await resources.async_get_info()
    for item in resources.async_items():
        if item["url"].split("?")[0] == CARD:
            if item["url"] != url or item["type"] != "module":
                await resources.async_update_item(
                    item["id"], {"url": url, "res_type": "module"}
                )
            return
    await resources.async_create_item({"url": url, "res_type": "module"})


async def async_setup(hass: HomeAssistant, config):
    await hass.http.async_register_static_paths(
        [StaticPathConfig("/smartrosary", str(Path(__file__).parent / "www"), False)]
    )
    await register_card(hass)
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
