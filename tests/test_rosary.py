"""Offline protocol and HA lifecycle tests. Never use a physical BLE adapter."""

import asyncio
import json
import struct
from datetime import UTC, datetime
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock

import pytest
from homeassistant.core import HomeAssistant

from custom_components.smartrosary import config_flow, sensor
from custom_components.smartrosary import coordinator as co
from custom_components.smartrosary import protocol as p


class Radio:
    is_connected = True
    code = 0xA1

    def __init__(self):
        self.services = self
        self.notifiers = {}
        self.writes = []
        self.packets = {
            p.SETTINGS: {
                "hardwareId": "esp32-s3-touch-amoled-1-8-portrait",
                "fwVersion": "2.20",
                "intentions": {"name": "private"},
            },
            p.PARTS: {"setsParts": {"joyful": [1, 2, 3, 4, 5]}},
            p.STATS: {
                "compact": True,
                "totals": {"decades": 9, "rosaries": 1, "beads": 100},
                "durations": {"totalRosaryMs": "120000"},
                "lastMystery": {"set": "Joyful", "index": 2},
            },
        }
        self.records = struct.pack("<IB", 1700000000, 4)
        self.ready = 1

    def get_characteristic(self, char):
        return True

    get_service = get_characteristic

    async def start_notify(self, c, fn):
        self.notifiers[c] = fn

    async def disconnect(self):
        self.is_connected = False

    async def read_gatt_char(self, c):
        return json.dumps(self.packets[c]).encode()

    async def write_gatt_char(self, c, data, response):
        self.writes.append((c, data[0]))
        if c == p.PAIR:
            assert len(data) == 17
            self.notifiers[c](c, bytes([self.code]))
        elif c == p.CTRL:
            assert data[0] == 112
            cmd = json.loads(data[1:])["cmd"]
            assert cmd in ("device.status.get", "sd.get")
            self.packets[p.UI] = {
                "cmd": cmd,
                "ok": True,
                "soc": 76,
                "sd": 1,
                "ready": self.ready,
                "total": 24000,
                "free": 8000,
            }
        elif c == p.H_CTRL:
            if data[0] == 0x71:
                assert data == b"\x71\x0bhistory.bin"
                self.notifiers[p.H_STATUS](
                    c, struct.pack("<BI", 208, len(self.records))
                )
            elif data[0] == 0x72:
                self.notifiers[p.H_DATA](c, self.records)
            else:
                assert data == b"\x73"
                self.notifiers[p.H_STATUS](c, struct.pack("<BI", 210, 0))
        else:
            pytest.fail("unexpected write")


@pytest.mark.asyncio
async def test_pair_read_revoke(monkeypatch):
    radio = Radio()
    monkeypatch.setattr(p, "establish_connection", AsyncMock(return_value=radio))
    await p.exchange(None, bytes(16), pairing=True)
    assert radio.writes == [(p.PAIR, 1)] and not radio.is_connected
    radio.is_connected = True
    snapshot = await p.exchange(None, bytes(16))
    assert radio.writes[1] == (p.PAIR, 5) and radio.writes[-1] == (p.H_CTRL, 115)
    assert snapshot["sd_free"] == 8000 and snapshot["soc"] == 76
    assert snapshot["totalRosaryMs"] == 120000 and snapshot["mystery"] == "joyful"
    assert "private" not in repr(snapshot) and not radio.is_connected
    radio.is_connected = True
    radio.code = 160
    with pytest.raises(p.Denied):
        await p.exchange(None, bytes(16))
    assert not radio.is_connected and radio.writes[-1] == (p.PAIR, 5)
    radio.services = MagicMock()
    radio.services.get_service.return_value = None
    with pytest.raises(p.Unsupported):
        await p.exchange(None, bytes(16))


@pytest.mark.parametrize(
    "model",
    [
        "esp32-c3",
        "esp32-s3-touch-amoled-1-75",
        "esp32-s3-touch-amoled-1-8-landscape",
        "esp32-s3-touch-amoled-1-8-portrait",
    ],
)
def test_models(model):
    radio = Radio()
    settings = {"hardwareId": model, "fwVersion": "2.20"}
    for sd, expected in [
        ({}, "unknown"),
        ({"ready": 0}, "absent"),
        ({"error": 1}, "error"),
        ({"ready": 1, "limited": 1}, "limited"),
        ({"ready": 1}, "ready"),
    ]:
        result = p.snapshot(settings, radio.packets[p.STATS], {}, {"sd": 1}, sd)
        assert result["sd"] == expected
    data = p.snapshot(settings, radio.packets[p.STATS], {}, {}, {})
    assert "sd" not in data and "soc" not in data
    with pytest.raises(p.BadData):
        p.snapshot(settings, {}, {}, {}, {})


def test_history():
    now = datetime(2026, 12, 25, 11, tzinfo=UTC)
    end = int(now.timestamp())
    data = b"".join(
        struct.pack("<IB", end - days * 86400, flag)
        for days, flag in [(0, 4), (1, 4), (1, 1), (2, 2), (-1, 4)]
    )
    report = p.summarize(data, now)
    assert report["streak"] == 2 and len(report["week"]) == 7
    assert sum(report["week"].values()) == 3 and report["last_prayer"] == end


@pytest.mark.asyncio
async def test_persistent_sensors_and_wake(monkeypatch, tmp_path):
    hass = HomeAssistant(str(tmp_path))
    entry = MagicMock()
    entry.entry_id = "demo"
    entry.data = {"address": "A1", "token": "00" * 16}
    entry.unique_id = "A1"
    entry.title = "Rosary"
    tasks = []

    def create(hass, coro, *args, **kwargs):
        tasks.append(asyncio.create_task(coro))

    entry.async_create_background_task = create
    now = [100]
    monkeypatch.setattr(co, "monotonic", lambda: now[0])
    monkeypatch.setattr(
        co.bluetooth, "async_ble_device_from_address", lambda *a, **kw: object()
    )
    radio = AsyncMock(side_effect=[{"soc": 33}, p.BadData(), {"soc": 80}, p.Denied()])
    monkeypatch.setattr(co, "exchange", radio)
    info = SimpleNamespace(address="A1", connectable=True, service_uuids=[p.SERVICE])
    assert config_flow.matches(info)
    device = entry.runtime_data = co.Rosary(hass, entry)
    await device.restore()
    for _ in range(10):
        device.advertisement(info)
    await tasks[-1]
    now[0] += 20
    device.advertisement(info)
    assert radio.await_count == 1
    new = entry.runtime_data = co.Rosary(hass, entry)
    await new.restore()
    battery = sensor.RosarySensor(entry, "soc")
    assert battery.native_value == 33 and battery.available
    for key in sensor.KEYS:
        entity = sensor.RosarySensor(entry, key)
        assert entity.unique_id == "A1_" + key
        assert "token" not in str(entity.extra_state_attributes)
        _ = entity.native_value
    new.advertisement(info)
    await tasks[-1]
    assert battery.native_value == 33 and new.data["sync"] == "retry"
    now[0] += 12
    new.advertisement(info)
    await tasks[-1]
    assert battery.native_value == 80
    now[0] += 46
    new.advertisement(info)
    await tasks[-1]
    assert battery.native_value == 80 and new.blocked
    new.away(info)
    new.advertisement(info)
    assert len(tasks) == 4 and entry.async_start_reauth.called


def test_translations():
    folder = Path(__file__).parents[1] / "custom_components/smartrosary/translations"
    for lang in ("de", "en", "es", "pt", "fr", "pl"):
        text = json.loads((folder / f"{lang}.json").read_text())
        assert {k.lower() for k in sensor.KEYS} == set(text["entity"]["sensor"])
