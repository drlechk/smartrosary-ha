"""Simulate early Smart Rosary battery readings without using a Bluetooth adapter."""

import asyncio
import json
from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest
from bleak import BleakError
from test_rosary import Radio

from custom_components.smartrosary import coordinator as co
from custom_components.smartrosary import protocol as p
from custom_components.smartrosary import sensor


class StartingRadio(Radio):
    def __init__(self, levels):
        super().__init__()
        self.levels = iter(levels)
        self.samples = []

    async def write_gatt_char(self, char, data, response):
        await super().write_gatt_char(char, data, response)
        if char == p.CTRL and json.loads(data[1:])["cmd"] == "device.status.get":
            self.samples.append(asyncio.get_running_loop().time())
            level = next(self.levels)
            if isinstance(level, BaseException):
                raise level
            self.packets[p.UI].update(
                soc=level, charging=len(self.samples) > 1, powered=True
            )


@pytest.mark.asyncio
async def test_boot_zero_is_replaced_before_first_snapshot(monkeypatch):
    radio = StartingRadio([0, 100])
    connect = AsyncMock(return_value=radio)
    monkeypatch.setattr(p, "establish_connection", connect)
    data = await p.exchange(None, bytes(16))
    assert data["soc"] == 100 and data["charging"] and data["powered"]
    assert data["sd_free"] == 8000 and len(data["week"]) == 7
    assert len(radio.samples) == 2 and radio.samples[1] - radio.samples[0] >= 1
    assert len([w for w in radio.writes if w == (p.H_CTRL, 0x71)]) == 1
    assert connect.await_count == 1 and not radio.is_connected


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "model",
    [
        "esp32-c3-01",
        "esp32-s3-touch-amoled-1-75",
        "esp32-s3-touch-amoled-1-8-landscape",
        "esp32-s3-touch-amoled-1-8-portrait",
    ],
)
async def test_first_valid_level_no_retry(model):
    radio = StartingRadio([1])
    radio.packets[p.SETTINGS]["hardwareId"] = model
    radio.ready = 0
    data = await p.collect(radio)
    assert data["soc"] == 1 and data["sd"] == "absent"
    assert len(radio.samples) == 1


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "second", [0, 17, None, False, -1, 101, TimeoutError(), BleakError()]
)
async def test_confirmation_does_not_invent_zero(monkeypatch, second):
    monkeypatch.setattr(p, "BATTERY_SETTLE", 0)
    radio = StartingRadio([0, second])
    data = await p.collect(radio)
    if type(second) is int and second in (0, 17):
        assert data["soc"] == second
    else:
        assert "soc" not in data
    assert data["rosaries"] == 1 and data["sd_free"] == 8000


@pytest.mark.asyncio
async def test_stats_only_recheck_and_missing_battery(monkeypatch):
    monkeypatch.setattr(p, "BATTERY_SETTLE", 0)
    radio = Radio()
    radio.get_characteristic = lambda char: char not in (p.CTRL, p.UI)
    original = radio.read_gatt_char
    levels = iter([0, 89, None])

    async def read(char):
        if char == p.STATS:
            radio.packets[char]["soc"] = next(levels)
        return await original(char)

    radio.read_gatt_char = read
    assert (await p.collect(radio))["soc"] == 89
    assert "soc" not in await p.collect(radio)


@pytest.mark.asyncio
async def test_late_check_skips_without_losing_history():
    radio = StartingRadio([0])
    data = await p.collect(radio, deadline=asyncio.get_running_loop().time() + 0.1)
    assert "soc" not in data and "week" in data and len(radio.samples) == 1


@pytest.mark.asyncio
@pytest.mark.parametrize("error", [p.Denied(), asyncio.CancelledError()])
async def test_confirmation_propagates_revocation_and_cancel(monkeypatch, error):
    monkeypatch.setattr(p, "BATTERY_SETTLE", 0)
    radio = StartingRadio([0, error])
    monkeypatch.setattr(p, "establish_connection", AsyncMock(return_value=radio))
    with pytest.raises(type(error)):
        await p.exchange(None, bytes(16))
    assert not radio.is_connected


@pytest.mark.asyncio
async def test_restore_suppresses_only_legacy_zero(monkeypatch):
    stored = {"soc": 0, "rosaries": 12}
    device = SimpleNamespace(
        store=SimpleNamespace(
            async_load=AsyncMock(return_value=stored), async_save=AsyncMock()
        ),
        entry=SimpleNamespace(data={"token": "00" * 16}),
        address="demo",
        hass=object(),
        data={},
        busy=False,
    )
    device.async_set_updated_data = lambda data: setattr(device, "data", data)
    await co.Rosary.restore(device)
    assert "soc" not in device.data and device.data["rosaries"] == 12
    monkeypatch.setattr(
        co.bluetooth, "async_ble_device_from_address", lambda *a, **kw: object()
    )
    monkeypatch.setattr(co, "exchange", AsyncMock(return_value={"soc": 0}))
    await co.Rosary.sync(device)
    device.store.async_load.return_value = device.store.async_save.await_args.args[0]
    await co.Rosary.restore(device)
    assert "_zero_confirmed" not in device.data
    battery = SimpleNamespace(key="soc", coordinator=device)
    assert sensor.RosarySensor.native_value.fget(battery) == 0


@pytest.mark.asyncio
async def test_disconnect_while_waiting_does_not_send_another_command(monkeypatch):
    radio = StartingRadio([])
    data = {"soc": 0, "rosaries": 12}

    async def disconnect(_delay):
        await radio.disconnect()

    monkeypatch.setattr(p.asyncio, "sleep", disconnect)
    await p.confirm_battery(radio, data, asyncio.get_running_loop().time(), True, None)
    assert data == {"rosaries": 12} and not radio.writes
