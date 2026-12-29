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
            p.SCHEDULE: {"present": False, "auto": False, "count": 0},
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
        return char not in (p.HOME_SERVICE, p.HOME_READ)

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
            assert cmd in ("device.status.get", "sd.get", "state.get")
            self.packets[p.UI] = {
                "cmd": cmd,
                "state": {
                    "flags": {
                        "session_active": True,
                        "mystery_pos": 2,
                        "mystery_part": 3,
                    }
                },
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
    assert snapshot["active_mystery"] == "luminous" and snapshot["active_part"] == 3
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
    entry.options = {}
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


@pytest.mark.asyncio
async def test_scan_until_visible(monkeypatch, tmp_path):
    hass = HomeAssistant(str(tmp_path))
    flow = config_flow.SmartRosaryFlow()
    flow.hass = hass
    flow.handler = "smartrosary"
    flow.flow_id = "test"
    flow.context = {"source": "user"}
    flow._async_current_ids = lambda: {"old"}
    infos = []
    receive = []
    cancel = MagicMock()

    def register(_, cb, *args):
        receive.append(cb)
        return cancel

    monkeypatch.setattr(co.bluetooth, "async_register_callback", register)
    monkeypatch.setattr(
        co.bluetooth, "async_discovered_service_info", lambda *a, **kw: infos
    )
    scan = await flow.async_step_user()
    assert scan["progress_action"] == "scanning"
    await asyncio.sleep(0)
    for address in ("old", "new"):
        info = SimpleNamespace(
            address=address, service_uuids=[p.SERVICE], connectable=True, name="Rosary"
        )
        infos.append(info)
        receive[0](info, None)
        await asyncio.sleep(0)
        if address == "old":
            assert not flow.search.done()
    await asyncio.wait_for(flow.search, 1)
    assert (await flow.async_step_user())["step_id"] == "choose"
    assert (await flow.async_step_choose())["data_schema"]({"address": "new"}) == {
        "address": "new"
    }
    cancel.assert_called_once()
    await flow.async_step_choose({"address": "scan"})
    await asyncio.sleep(0)
    flow.search.cancel()
    with pytest.raises(asyncio.CancelledError):
        await flow.search
    assert cancel.call_count == 2


@pytest.mark.asyncio
async def test_scheduler():
    now = datetime(2026, 12, 25, 11, tzinfo=UTC)
    end = int(now.timestamp())
    meta = {
        "auto": True,
        "selected": 0,
        "count": 1,
        "present": True,
        "hideExpired": True,
    }
    slot = (end - 1000, 0, 2, 4)
    match = struct.pack("<IB", end - 10, 81)

    def status(records=match, slots=None, **change):
        return p.schedule_status({**meta, **change}, slots or [slot], records, now)[
            "intention_status"
        ]

    assert status() == "matched"
    for flag in (80, 83, 49, 85):
        assert status(struct.pack("<IB", end - 10, flag)) == "unconfirmed"
    assert status(struct.pack("<IB", end - 86400, 81)) == "unconfirmed"
    assert status(None) == "unavailable_data"
    assert status(slots=[slot, slot], selected=1) == "ambiguous"
    assert status(auto=False) == "inactive"
    assert status(slots=[(end + 1, 0, 2, 4)]) == "inactive"
    assert status(slots=[(end - 40, end, 2, 4)]) == "inactive"
    assert status(slots=[(end - 40, end, 2, 4)], hideExpired=False) == "matched"
    client = AsyncMock()
    client.services = MagicMock()
    data = {
        "present": True,
        "index": 0,
        "title": "Sample title",
        "desc": "sensitive",
        "start": slot[0],
        "end": 0,
        "set": 2,
        "part": 4,
    }
    client.read_gatt_char.side_effect = [
        json.dumps(x).encode() for x in (meta, data, meta, {**data, "index": 1})
    ]
    result = await p.read_schedule(client, match, now)
    assert result["active_slot"] == 1 and result["intention_status"] == "matched"
    assert "sensitive" not in repr(result)
    assert result["intention_title"] == "Sample title"
    assert result["prayed_title"] == "Sample title"
    old = (end - 2000, end - 500, 2, 4)
    new = (end - 500, 0, 2, 4)
    history = struct.pack("<IB", end - 700, 81) + struct.pack("<IB", end - 800, 81)
    for stamp, flag in [(end, 80), (end, 83), (end + 1, 81), (0, 81)]:
        history += struct.pack("<IB", stamp, flag)
    prayer = p.last_intention(history, now)
    assert prayer == {"prayed_at": end - 700, "prayed_set": 2, "prayed_part": 4}
    assert p.prayed_title(prayer, [new, old], ["Now", "Then"]) == "Then"
    assert not p.prayed_title(prayer, [new], ["Now"])
    assert not p.prayed_title(prayer, [old, old], ["One", "Two"])
    assert not p.last_intention(None, now)
    assert not p.last_intention(struct.pack("<IB", end, 80), now)
    client.write_gatt_char.assert_awaited_once_with(
        p.ENTRY, b"\x00\x00\xff\xff", response=True
    )
    with pytest.raises(p.BadData):
        await p.read_schedule(client, match, now)


@pytest.mark.asyncio
async def test_minute_and_manual_refresh(monkeypatch, tmp_path):
    hass = HomeAssistant(str(tmp_path))
    entry = MagicMock()
    entry.entry_id = "demo2"
    entry.data = {"address": "A1"}
    entry.options = {}
    device = co.Rosary(hass, entry)
    await device.restore()
    times = [0]
    starts = []
    monkeypatch.setattr(co, "monotonic", lambda: times[0])

    def start():
        starts.append(times[0])
        device.read = True

    monkeypatch.setattr(device, "_start", start)
    info = SimpleNamespace(address="A1", connectable=True, time=0)
    monkeypatch.setattr(co.bluetooth, "async_last_service_info", lambda *a, **kw: info)
    for t in range(125):
        times[0] = t
        device.advertisement(info)
    assert starts == [0, 60, 120]
    entry.options = {"interval": 0}
    for t in range(125, 201):
        times[0] = t
        device.advertisement(info)
    assert len(starts) == 3
    device.refresh()
    assert len(starts) == 3
    info.time = 200
    device.refresh()
    assert starts[-1] == 200
    device.busy = True
    device.refresh()
    assert len(starts) == 4


@pytest.mark.asyncio
async def test_card_registration(tmp_path):
    from homeassistant.components.lovelace.resources import ResourceStorageCollection

    from custom_components.smartrosary import CARD, LOVELACE_DATA, register_card

    hass = HomeAssistant(str(tmp_path))
    resources = ResourceStorageCollection(hass, MagicMock())
    resources.loaded = True
    hass.data[LOVELACE_DATA] = SimpleNamespace(
        resource_mode="storage", resources=resources
    )
    await register_card(hass)
    (item,) = resources.async_items()
    assert item["type"] == "module" and item["url"].startswith(CARD + "?")
    item["url"] = CARD + "?v=0.1.0"
    await register_card(hass)
    await register_card(hass)
    (updated,) = resources.async_items()
    assert updated["id"] == item["id"] and updated["url"].endswith("?v=0.2.6")


def test_prayer_state_and_completed():
    def active(value, kind=1, part=4):
        return p.prayer_state(
            {
                "state": {
                    "flags": {
                        "session_active": value,
                        "mystery_pos": kind,
                        "mystery_part": part,
                    }
                }
            }
        )

    assert active(False) == {"active_mystery": "idle"}
    assert active(None) == active(1) == active(True, 6) == {}
    assert active(True, 3, 5) == {"active_mystery": "sorrowful", "active_part": 5}
    now = datetime(2026, 12, 25, 11, tzinfo=UTC)
    end = int(now.timestamp())
    data = b"".join(
        struct.pack("<IB", end - delta, flag)
        for delta, flag in [(100, 36), (5, 81), (0, 43), (1, 160)]
    )
    assert p.summarize(data, now)["completed_decade"] == {
        "at": end - 5,
        "group": "luminous",
        "part": 4,
    }


def test_week_segments_local_days_weights_and_order():
    from zoneinfo import ZoneInfo

    now = datetime(2026, 12, 28, 12, tzinfo=ZoneInfo("Europe/Berlin"))
    midnight = int(now.replace(hour=0).timestamp())
    rows = [
        (midnight, 1, 1, 0),
        (midnight, 1, 1, 0),
        (midnight, 2, 5, 1),
        (midnight, 4, 3, 0),
        (midnight, 5, 0, 0),
        (midnight, 6, 0, 0),
        (midnight - 1, 3, 2, 1),
        (midnight - 1, 0, 3, 0),
        (midnight - 1, 7, 7, 1),
        (midnight - 1, 6, 0, 2),
        (midnight - 6 * 86400, 2, 1, 0),
        (midnight - 6 * 86400 - 1, 1, 1, 0),
        (int(now.timestamp()) + 1, 3, 3, 0),
    ]
    payload = b"".join(
        struct.pack("<IB", stamp, kind << 5 | part << 2 | flag)
        for stamp, kind, part, flag in rows
    )
    report = p.summarize(payload, now)
    assert report["week_segments"] == {
        "2026-12-28": [
            [6, 0, False, 1],
            [5, 0, False, 1],
            [4, 3, False, 1],
            [1, 1, False, 2],
            [2, 5, True, 1],
        ],
        "2026-12-27": [[0, 3, False, 1], [7, 0, True, 1], [3, 2, True, 1]],
        "2026-12-22": [[2, 1, False, 1]],
    }
    for day, total in report["week"].items():
        assert sum(part[3] for part in report["week_segments"].get(day, [])) == total
    assert p.summarize(b"", now)["week_segments"] == {}
    entity = SimpleNamespace(key="last_sync", coordinator=SimpleNamespace(data=report))
    attrs = sensor.RosarySensor.extra_state_attributes.fget(entity)
    assert "week_segments" in sensor.RosarySensor._unrecorded_attributes
    assert "week_segments" not in attrs["smartrosary"]
    assert attrs["week_segments"] == report["week_segments"]


class ParallelRadio(Radio):
    def get_characteristic(self, char):
        return True

    get_service = get_characteristic

    def __init__(self):
        super().__init__()
        self.records *= 111
        self.pending = False
        self.revoke = False
        self.queries = []
        self.packets[p.SCHEDULE] = {"auto": True, "count": 1, "present": True}

    async def write_gatt_char(self, c, data, response):
        if c == p.PAIR:
            return await super().write_gatt_char(c, data, response)
        assert c == p.HOME_READ and response
        if len(data) == 17:
            assert data[0] == 5
            self.reply = bytes([self.code])
            return
        opcode, arg = struct.unpack("<BI", data)
        self.queries.append((opcode, arg))
        if opcode == 9:
            body = struct.pack("<I", len(self.records))
        elif opcode == 10:
            body = self.records[arg : arg + 500]
        else:
            body = json.dumps(
                {
                    1: self.packets[p.SETTINGS],
                    2: self.packets[p.STATS],
                    3: self.packets[p.PARTS],
                    4: {"soc": 76, "sd": 1},
                    5: {"ready": 1, "total": 24000, "free": 8000},
                    6: {"state": {"flags": {"session_active": False}}},
                    7: self.packets[p.SCHEDULE],
                    8: {
                        "index": arg,
                        "present": True,
                        "start": 1,
                        "end": 2,
                        "set": 1,
                        "part": 1,
                    },
                }[opcode]
            ).encode()
        self.pending = True
        self.reply = bytes([0xA1]) + body

    async def read_gatt_char(self, c):
        assert c == p.HOME_READ
        if self.pending:
            self.pending = False
            return bytes([0])
        if self.revoke and self.queries:
            return bytes([0xA0])
        return self.reply


@pytest.mark.asyncio
async def test_parallel_reader(monkeypatch):
    radio = ParallelRadio()
    monkeypatch.setattr(p, "establish_connection", AsyncMock(return_value=radio))
    result = await p.exchange(None, bytes(16))
    assert result["soc"] == 76 and result["sd_free"] == 8000
    assert result["active_mystery"] == "idle"
    assert (10, 500) in radio.queries and (8, 0) in radio.queries
    assert not radio.writes and not radio.notifiers and not radio.is_connected


@pytest.mark.asyncio
@pytest.mark.parametrize("revoke", [True, False])
async def test_parallel_denied_never_falls_back(monkeypatch, revoke):
    radio = ParallelRadio()
    radio.revoke = revoke
    if not revoke:
        radio.code = 0xA0
    monkeypatch.setattr(p, "establish_connection", AsyncMock(return_value=radio))
    with pytest.raises(p.Denied):
        await p.exchange(None, bytes(16))
    assert not radio.writes and not radio.notifiers and not radio.is_connected


@pytest.mark.asyncio
async def test_parallel_pairing_still_needs_regular_consent(monkeypatch):
    radio = ParallelRadio()
    monkeypatch.setattr(p, "establish_connection", AsyncMock(return_value=radio))
    await p.exchange(None, bytes(16), pairing=True)
    assert radio.writes == [(p.PAIR, 1)] and not radio.queries
