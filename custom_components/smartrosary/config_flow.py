"""Discover connectable devices. Only a confirmed form may initiate pairing."""

import re
import secrets

import voluptuous as vol
from bleak import BleakError
from homeassistant import config_entries
from homeassistant.components import bluetooth
from homeassistant.const import CONF_ADDRESS, CONF_TOKEN

from .coordinator import DOMAIN
from .protocol import SERVICE, Denied, Unsupported, exchange


def matches(info):
    return info.connectable and (
        SERVICE in info.service_uuids
        or re.fullmatch(r"rosary-[\da-f]{8}", info.name or "", re.IGNORECASE)
    )


def label(info):
    return f"{info.name or 'Smart Rosary'} ({info.address})"


class SmartRosaryFlow(config_entries.ConfigFlow, domain=DOMAIN):
    VERSION = 1
    address = ""
    name = ""

    async def async_step_bluetooth(
        self, discovery_info: bluetooth.BluetoothServiceInfoBleak
    ):
        if not matches(discovery_info):
            return self.async_abort(reason="not_supported")
        self.address = discovery_info.address
        self.name = label(discovery_info)
        await self.async_set_unique_id(self.address)
        self._abort_if_unique_id_configured()
        self.context["title_placeholders"] = {"name": self.name}
        return await self.async_step_confirm()

    async def async_step_user(self, user_input=None):
        choices = {
            info.address: label(info)
            for info in bluetooth.async_discovered_service_info(
                self.hass, connectable=True
            )
            if matches(info) and info.address not in self._async_current_ids()
        }
        if not choices:
            return self.async_abort(reason="no_devices_found")
        if user_input and user_input[CONF_ADDRESS] in choices:
            self.address = user_input[CONF_ADDRESS]
            self.name = choices[self.address]
            await self.async_set_unique_id(self.address)
            self._abort_if_unique_id_configured()
            return await self.async_step_confirm()
        return self.async_show_form(
            step_id="user",
            data_schema=vol.Schema({vol.Required(CONF_ADDRESS): vol.In(choices)}),
        )

    async def async_step_reauth(self, entry_data):
        self.address = entry_data[CONF_ADDRESS]
        self.name = self._get_reauth_entry().title
        return await self.async_step_confirm()

    async def async_step_confirm(self, user_input=None):
        errors = {}
        if user_input is not None:
            device = bluetooth.async_ble_device_from_address(
                self.hass, self.address, connectable=True
            )
            if device is None:
                errors["base"] = "cannot_connect"
            else:
                token = secrets.token_bytes(16)
                try:
                    await exchange(device, token, pairing=True)
                except Denied:
                    errors["base"] = "denied"
                except Unsupported:
                    errors["base"] = "unsupported"
                except (TimeoutError, BleakError, OSError):
                    errors["base"] = "cannot_connect"
                else:
                    data = {CONF_ADDRESS: self.address, CONF_TOKEN: token.hex()}
                    if self.source == config_entries.SOURCE_REAUTH:
                        return self.async_update_reload_and_abort(
                            self._get_reauth_entry(), data=data
                        )
                    return self.async_create_entry(
                        title="Smart Rosary " + self.address.replace(":", "")[-4:],
                        data=data,
                    )
        return self.async_show_form(
            step_id="confirm",
            data_schema=vol.Schema({}),
            description_placeholders={"name": self.name},
            errors=errors,
        )
