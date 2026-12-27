"""Read-only Smart Rosary GATT client. Pair only in the user-confirmed flow."""

import asyncio
import json
import struct
from collections import Counter
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

from bleak import BleakClient, BleakError
from bleak_retry_connector import establish_connection

SERVICE = "12345678-1234-5678-1234-56789abcdef0"
INFO = "b8a7a0e2-1a5d-4c1e-9d93-2c9e2b9e10"
PAIR, STATS, SETTINGS, PARTS, CTRL, UI = (
    INFO + x for x in ("fe", "01", "02", "03", "ff", "12")
)
HISTORY = "12345678-1234-5678-1234-56789abcf10"
H_CTRL, H_DATA, H_STATUS = (HISTORY + x for x in "134")
SETS = ("joyful", "luminous", "sorrowful", "glorious", "none")


class Denied(Exception):
    """The device rejected the pairing or no longer knows this app."""


class Unsupported(Exception):
    """Required Smart Rosary characteristics are missing."""


class BadData(Exception):
    """Invalid or incomplete response. Never include the raw payload."""


async def authorize(client, token: bytes, pairing: bool):
    if (
        len(token) != 16
        or not client.services.get_service(SERVICE)
        or not all(
            client.services.get_characteristic(c) for c in (PAIR, STATS, SETTINGS)
        )
    ):
        raise Unsupported
    result = asyncio.get_running_loop().create_future()

    def notify(_, packet):
        if not result.done() and packet and packet[0] in (0xA0, 0xA1, 0xE0):
            result.set_result(packet[0])

    await client.start_notify(PAIR, notify)
    # CHECK_PAIR silently verifies an existing grant. It never prompts again.
    await client.write_gatt_char(
        PAIR, bytes([1 if pairing else 5]) + token, response=True
    )
    code = await asyncio.wait_for(result, 26 if pairing else 6)
    if code == 0xE0:
        raise Unsupported
    if code != 0xA1:
        raise Denied


async def read_json(client, characteristic):
    raw = await client.read_gatt_char(characteristic)
    try:
        data = json.loads(raw.split(b"\0", 1)[0])
    except (ValueError, UnicodeError) as err:
        raise BadData from err
    if not isinstance(data, dict):
        raise BadData
    if data.get("requireConsent"):
        raise Denied
    return data


async def command(client, name):
    """Only request public status, never write preferences or touch input."""
    if name not in ("device.status.get", "sd.get"):
        raise ValueError
    if not all(client.services.get_characteristic(c) for c in (CTRL, UI)):
        return {}
    request = b"\x70" + json.dumps({"cmd": name}, separators=(",", ":")).encode()
    await client.write_gatt_char(CTRL, request, response=True)
    for _ in range(16):
        await asyncio.sleep(0.12)
        try:
            data = await read_json(client, UI)
        except BadData:
            continue
        if data.get("cmd") == name:
            return data if data.get("ok") else {}
    return {}


async def history(client):
    """Read the fixed dashboard history file, with one outstanding request."""
    queue = asyncio.Queue(maxsize=4)

    def receive(kind, data):
        if not queue.full():
            queue.put_nowait((kind, bytes(data)))

    await client.start_notify(H_STATUS, lambda _, data: receive("status", data))
    await client.start_notify(H_DATA, lambda _, data: receive("data", data))

    async def request(payload, code=None):
        await client.write_gatt_char(H_CTRL, payload, response=True)
        kind, data = await asyncio.wait_for(queue.get(), 2)
        if code is None and kind == "data" and data:
            return data
        if kind == "status" and len(data) >= 5 and data[0] == code:
            return int.from_bytes(data[1:5], "little")
        raise BadData

    size = await request(b"\x71\x0bhistory.bin", 0xD0)
    try:
        if size % 5 or size > 512_000:
            raise BadData
        output = bytearray()
        while len(output) < size:
            output.extend(await request(b"\x72\x00\x00"))
        if len(output) != size:
            raise BadData
        return output
    finally:
        if client.is_connected:
            await request(b"\x73", 0xD2)


def summarize(payload, now):
    """Use the same calendar as the Dashboard. Keep no individual events."""
    days = Counter()
    latest = 0
    for timestamp, flags in struct.iter_unpack("<IB", payload):
        if flags & 2 or not 1577836800 <= timestamp <= now.timestamp():
            continue
        latest = max(timestamp, latest)
        days[datetime.fromtimestamp(timestamp, now.tzinfo).date()] += 1
    today = now.date()
    day = today if today in days else today - timedelta(days=1)
    streak = 0
    while day in days:
        streak += 1
        day -= timedelta(days=1)
    return {
        "week": {
            str(today - timedelta(days=i)): days[today - timedelta(days=i)]
            for i in reversed(range(7))
        },
        "streak": streak,
        "last_prayer": latest or None,
    }


def count(value):
    if type(value) is str and value.isascii() and value.isdigit() and len(value) <= 20:
        value = int(value)
    return value if type(value) is int and 0 <= value < 2**64 else None


def fields(data):
    return data if isinstance(data, dict) else {}


def snapshot(settings, stats, parts, status, sd):
    totals = fields(stats.get("totals"))
    if (
        not isinstance(settings.get("fwVersion"), str)
        or not totals
        or count(totals.get("rosaries")) is None
    ):
        raise BadData
    result = {
        k: count(totals.get(k))
        for k in (
            "beads",
            "paters",
            "glorias",
            "decades",
            "rosaries",
            "chaplets",
            "peaceRosaries",
        )
    }
    for key in ("fwVersion", "hardwareId"):
        if isinstance(settings.get(key), str):
            result[key] = settings[key][:80]
    for key in ("soc", "charging", "powered", "rssi"):
        val = status.get(key, stats.get(key))
        if (
            (key == "soc" and type(val) is int and 0 <= val <= 100)
            or (key == "rssi" and type(val) is int and -127 <= val <= 20)
            or (key in ("powered", "charging") and type(val) is bool)
        ):
            result[key] = val
    result["streak"] = count(stats.get("streakDays"))
    result["last_prayer"] = count(stats.get("lastPrayer")) or None
    last = fields(stats.get("lastMystery"))
    if str(last.get("set")).lower() in (*SETS, "chaplet", "peace"):
        result["mystery"] = last["set"].lower()
        result["part"] = count(last.get("index"))
    for name in SETS:
        values = fields(parts.get("setsParts")).get(name)
        if (
            isinstance(values, list)
            and len(values) == 5
            and all(count(v) is not None for v in values)
        ):
            result[name] = [count(v) for v in values]
    for unit in ("Bead", "Decade", "Rosary", "Chaplet", "PeaceRosary"):
        for prefix in ("avg", "total"):
            key = prefix + unit + "Ms"
            result[key] = count(fields(stats.get("durations")).get(key))
    if status.get("sd") == 1:
        result["sd"] = "unknown"
        if sd.get("error"):
            result["sd"] = "error"
        elif sd.get("ready") == 1:
            result["sd"] = "limited" if sd.get("limited") else "ready"
            for key in ("total", "free"):
                result["sd_" + key] = count(sd.get(key))
        elif sd.get("ready") == 0:
            result["sd"] = "absent"
    return {k: v for k, v in result.items() if v is not None}


async def collect(client):
    settings = await read_json(client, SETTINGS)
    stats = await read_json(client, STATS)
    parts = (
        await read_json(client, PARTS)
        if client.services.get_characteristic(PARTS)
        else {}
    )
    status = await command(client, "device.status.get")
    sd = await command(client, "sd.get") if status.get("sd") == 1 else {}
    data = snapshot(settings, stats, parts, status, sd)
    if all(client.services.get_characteristic(c) for c in (H_CTRL, H_DATA, H_STATUS)):
        try:
            async with asyncio.timeout(12):
                records = await history(client)
            summary = summarize(records, datetime.now(ZoneInfo("Europe/Berlin")))
            for k, v in summary.items():
                if v is not None:
                    data.setdefault(k, v)
        except (BleakError, TimeoutError, BadData):
            # History is optional. Do not claim an empty week if unavailable.
            pass
    return data


async def exchange(device, token, *, pairing=False):
    """Keep the radio free for Companion, the Installer and the Dashboard."""
    async with asyncio.timeout(18):
        client = await establish_connection(
            BleakClient, device, "Smart Rosary", max_attempts=2
        )
    try:
        async with asyncio.timeout(35):
            await authorize(client, token, pairing)
            if not pairing:
                return await collect(client)
    finally:
        async with asyncio.timeout(6):
            await client.disconnect()
