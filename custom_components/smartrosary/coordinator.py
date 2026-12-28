"""Read on wake and on fresh advertisements at the chosen cadence, including with unchanged advertisements."""

import logging
from time import monotonic

from bleak import BleakError
from homeassistant.components import bluetooth
from homeassistant.core import callback
from homeassistant.helpers.storage import Store
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator
from homeassistant.util.dt import utcnow

from .protocol import BadData, Denied, Unsupported, exchange

DOMAIN = "smartrosary"
QUIET = 45


class Rosary(DataUpdateCoordinator[dict]):
    def __init__(self, hass, entry):
        super().__init__(
            hass, logging.getLogger(__name__), name=DOMAIN, config_entry=entry
        )
        self.entry = entry
        self.address = entry.data["address"]
        self.store = Store(hass, 1, f"{DOMAIN}.{entry.entry_id}", private=True)
        self.seen = None
        self.read = False
        self.busy = False
        self.blocked = False
        self.retry_after = 0
        self.failures = 0
        self.last_attempt = None

    async def restore(self):
        saved = await self.store.async_load() or {}
        # Legacy snapshots can contain an unverified boot-time zero. Keep
        # verified empty batteries across restarts without changing entity IDs.
        confirmed = saved.pop("_zero_confirmed", False)
        if saved.get("soc") == 0 and not confirmed:
            saved.pop("soc")
        self.async_set_updated_data({**saved, "sync": "waiting"})

    @callback
    def listen(self):
        self.entry.async_on_unload(
            bluetooth.async_register_advertisement_callback(
                self.hass, self.advertisement, self.address
            )
        )
        self.entry.async_on_unload(
            bluetooth.async_track_unavailable(
                self.hass, self.away, self.address, connectable=True
            )
        )
        current = bluetooth.async_last_service_info(
            self.hass, self.address, connectable=True
        )
        if current and monotonic() - current.time < QUIET:
            self.advertisement(current)

    @callback
    def away(self, _info):
        if not self.busy:
            self.seen = None

    @callback
    def advertisement(self, info):
        if self.blocked or not info.connectable or info.address != self.address:
            return
        now = monotonic()
        if not self.busy and (self.seen is None or now - self.seen >= QUIET):
            self.read = False
            self.retry_after = self.failures = 0
        self.seen = now
        interval = self.entry.options.get("interval", 1)
        if self.busy or now < self.retry_after:
            return
        if self.read and (
            not interval
            or self.last_attempt is None
            or now - self.last_attempt < 60 * interval
        ):
            return
        self.last_attempt = now
        self._start()

    @callback
    def refresh(self):
        if self.blocked or self.busy:
            return
        self.read = False
        self.retry_after = self.failures = 0
        current = bluetooth.async_last_service_info(
            self.hass, self.address, connectable=True
        )
        if not current or monotonic() - current.time >= QUIET:
            self.async_set_updated_data({**self.data, "sync": "waiting"})
            return
        self.advertisement(current)

    @callback
    def _start(self):
        self.busy = True
        # The Bluetooth manager records its new nearest proxy after this callback.
        self.entry.async_create_background_task(
            self.hass, self.sync(), "Smart Rosary snapshot", eager_start=False
        )

    async def sync(self):
        try:
            self.async_set_updated_data({**self.data, "sync": "reading"})
            device = bluetooth.async_ble_device_from_address(
                self.hass, self.address, connectable=True
            )
            if device is None:
                raise BadData
            snapshot = await exchange(device, bytes.fromhex(self.entry.data["token"]))
            snapshot["last_sync"] = utcnow().isoformat()
            stored = snapshot
            if snapshot.get("soc") == 0:
                stored = {**snapshot, "_zero_confirmed": True}
            await self.store.async_save(stored)
            self.read = True
            self.async_set_updated_data({**snapshot, "sync": "saved"})
        except Denied:
            self.blocked = True
            self.async_set_updated_data({**self.data, "sync": "revoked"})
            self.entry.async_start_reauth(self.hass)
        except Unsupported:
            self.read = True
            self.last_attempt = None
            self.async_set_updated_data({**self.data, "sync": "unsupported"})
        except (BleakError, TimeoutError, OSError, BadData):
            self.failures += 1
            self.retry_after = monotonic() + min(
                120, 10 * 2 ** min(4, self.failures - 1)
            )
            self.async_set_updated_data({**self.data, "sync": "retry"})
        finally:
            self.busy = False
            self.seen = monotonic()

    async def _async_update_data(self):
        # Entity refreshes must not start another radio session.
        return self.data
