"""Stable entities backed by the most recent local snapshot."""

from datetime import UTC, datetime

from homeassistant.components.sensor import SensorDeviceClass as Class
from homeassistant.components.sensor import SensorEntity
from homeassistant.components.sensor import SensorStateClass as State
from homeassistant.helpers.device_registry import CONNECTION_BLUETOOTH, DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .coordinator import DOMAIN

PARALLEL_UPDATES = 0
TOTALS = (
    "beads",
    "paters",
    "glorias",
    "decades",
    "rosaries",
    "chaplets",
    "peaceRosaries",
)
DURATIONS = (
    "avgBeadMs",
    "avgDecadeMs",
    "avgRosaryMs",
    "avgChapletMs",
    "avgPeaceRosaryMs",
    "totalRosaryMs",
)
KEYS = (
    "last_sync",
    "intention_status",
    "active_slot",
    "scheduler",
    "sync",
    "soc",
    "rssi",
    "fwVersion",
    "last_prayer",
    "streak",
    "mystery",
    "sd",
    "sd_free",
    *TOTALS,
    *DURATIONS,
)


async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities(RosarySensor(entry, key) for key in KEYS)


class RosarySensor(CoordinatorEntity, SensorEntity):
    _attr_has_entity_name = True
    _unrecorded_attributes = frozenset({"intention_title", "prayed_title", "week_segments"})

    def __init__(self, entry, key):
        super().__init__(entry.runtime_data)
        self.key = key
        self._attr_translation_key = key.lower()
        self._attr_unique_id = f"{entry.unique_id}_{key}"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.unique_id)},
            connections={(CONNECTION_BLUETOOTH, entry.data["address"])},
            name=entry.title,
            manufacturer="Smart Rosary",
        )
        self._attr_icon = "mdi:cross" if key in TOTALS else "mdi:circle-outline"
        if key in ("last_sync", "last_prayer"):
            self._attr_device_class = Class.TIMESTAMP
            self._attr_icon = "mdi:clock-outline"
        elif key in ("soc", "rssi", "sd_free"):
            self._attr_device_class = {
                "soc": Class.BATTERY,
                "rssi": Class.SIGNAL_STRENGTH,
                "sd_free": Class.DATA_SIZE,
            }[key]
            self._attr_native_unit_of_measurement = {
                "soc": "%",
                "rssi": "dBm",
                "sd_free": "B",
            }[key]
            self._attr_state_class = State.MEASUREMENT
            self._attr_icon = None
        elif key in TOTALS:
            self._attr_state_class = State.TOTAL_INCREASING
        elif key in DURATIONS:
            self._attr_device_class = Class.DURATION
            self._attr_native_unit_of_measurement = "s"
            self._attr_state_class = (
                State.MEASUREMENT if key.startswith("avg") else State.TOTAL_INCREASING
            )
            self._attr_icon = "mdi:timer-outline"
        elif key in ("sd", "sync", "mystery", "scheduler", "intention_status"):
            self._attr_device_class = Class.ENUM
            self._attr_options = {
                "scheduler": ["enabled", "disabled"],
                "intention_status": [
                    "matched",
                    "unconfirmed",
                    "ambiguous",
                    "inactive",
                    "unavailable_data",
                ],
                "sync": [
                    "waiting",
                    "reading",
                    "saved",
                    "retry",
                    "revoked",
                    "unsupported",
                ],
                "sd": ["ready", "absent", "error", "limited", "unknown"],
                "mystery": [
                    "joyful",
                    "luminous",
                    "sorrowful",
                    "glorious",
                    "none",
                    "chaplet",
                    "peace",
                ],
            }[key]
            self._attr_icon = {
                "scheduler": "mdi:calendar-clock",
                "intention_status": "mdi:calendar-check",
                "sd": "mdi:micro-sd",
                "sync": "mdi:bluetooth",
                "mystery": "mdi:book-open-variant",
            }[key]

    @property
    def native_value(self):
        value = self.coordinator.data.get(self.key)
        if value is None:
            return None
        if self.key == "last_sync":
            return datetime.fromisoformat(value)
        if self.key == "last_prayer":
            return (
                datetime.fromtimestamp(value, UTC)
                if 1577836800 <= value < 4102444800
                else None
            )
        if self.key in DURATIONS:
            return round(value / 1000, 3)
        return value

    @property
    def extra_state_attributes(self):
        if self.key == "last_sync":
            snapshot = dict(self.coordinator.data)
            title = snapshot.pop("intention_title", None)
            prayed = snapshot.pop("prayed_title", None)
            segments = snapshot.pop("week_segments", None)
            return {
                "week_segments": segments,
                "smartrosary": snapshot,
                "intention_title": title,
                "prayed_title": prayed,
            }
        return None
