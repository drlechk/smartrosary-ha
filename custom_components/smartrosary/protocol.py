"""Read-only Smart Rosary GATT client. Pair only in the user-confirmed flow."""

import asyncio
import json
import struct
from collections import Counter
from datetime import datetime, timedelta

from bleak import BleakClient, BleakError
from bleak_retry_connector import establish_connection
from homeassistant.util import dt as dt_util

SERVICE = "12345678-1234-5678-1234-56789abcdef0"
INFO = "b8a7a0e2-1a5d-4c1e-9d93-2c9e2b9e10"
HOME_SERVICE, HOME_READ = INFO + "31", INFO + "32"
SCHEDULE, ENTRY = INFO + "10", INFO + "11"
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


class HomeReader:
    """One read-only link. Never use the foreground characteristic cache or CCCDs."""

    def __init__(self, client):
        self.client = client
        self.services = client.services

    @property
    def is_connected(self):
        return self.client.is_connected

    async def open(self, token):
        if len(token) != 16 or not self.services.get_service(SERVICE):
            raise Unsupported
        await self.client.write_gatt_char(HOME_READ, bytes([5]) + token, response=True)
        if await self.client.read_gatt_char(HOME_READ) != bytes([0xA1]):
            raise Denied

    async def query(self, opcode, argument=0):
        await self.client.write_gatt_char(
            HOME_READ, struct.pack("<BI", opcode, argument), response=True
        )
        async with asyncio.timeout(2):
            while True:
                data = await self.client.read_gatt_char(HOME_READ)
                if data == bytes([0xA0]):
                    raise Denied
                if data == bytes([0]):
                    await asyncio.sleep(0.015)
                    continue
                if not 2 <= len(data) <= 501 or data[0] != 0xA1:
                    raise BadData
                return data[1:]

    async def records(self):
        raw = await self.query(9)
        if len(raw) != 4:
            raise BadData
        size = int.from_bytes(raw, "little")
        if size % 5 or size > 512_000:
            raise BadData
        records = bytearray()
        for offset in range(0, size, 500):
            block = await self.query(10, offset)
            required = min(500, size - offset)
            if len(block) < required:
                raise BadData
            records.extend(block[:required])
        return records


async def read_json(client, characteristic):
    if isinstance(client, HomeReader):
        opcode = {SETTINGS: 1, STATS: 2, PARTS: 3, SCHEDULE: 7}[characteristic]
        return decode_json(await client.query(opcode))
    return decode_json(await client.read_gatt_char(characteristic))


def decode_json(raw):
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
    if name not in ("device.status.get", "sd.get", "state.get"):
        raise ValueError
    if isinstance(client, HomeReader):
        opcode = {"device.status.get": 4, "sd.get": 5, "state.get": 6}[name]
        return decode_json(await client.query(opcode))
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
    if isinstance(client, HomeReader):
        return await client.records()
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
    dates = [now.date() - timedelta(days=i) for i in reversed(range(7))]
    segments = {date: Counter() for date in dates}
    days = Counter()
    latest = 0
    decade = {}
    for timestamp, flags in struct.iter_unpack("<IB", payload):
        if flags & 2 or not 1577836800 <= timestamp <= now.timestamp():
            continue
        latest = max(timestamp, latest)
        mystery, part = flags >> 5, (flags >> 2) & 7
        if 1 <= mystery <= 4 and 1 <= part <= 5 and timestamp >= decade.get("at", 0):
            decade = {"at": timestamp, "group": SETS[mystery - 1], "part": part}
        date = datetime.fromtimestamp(timestamp, now.tzinfo).date()
        days[date] += 1
        if date in segments:
            # Dashboard history treats part zero as a whole prayer. Keep unknown
            # records neutral and never infer an intention title from this flag.
            if part == 0:
                mystery = 6 if mystery == 6 else 5
            elif mystery > 4 or part > 5:
                mystery, part = 7, 0
            segments[date][(bool(flags & 1), mystery, part)] += 1
    today = now.date()
    day = today if today in days else today - timedelta(days=1)
    streak = 0
    while day in days:
        streak += 1
        day -= timedelta(days=1)
    return {
        "week": {str(date): days[date] for date in dates},
        # Bottom to top, matching the Dashboard's firmware stack order.
        "week_segments": {
            str(date): [
                [kind, part, marked, counts[marked, kind, part]]
                for marked, kind, part in sorted(
                    counts, key=lambda key: (key[0], -key[1], -key[2])
                )
            ]
            for date, counts in segments.items()
            if counts
        },
        "streak": streak,
        "last_prayer": latest or None,
        "completed_decade": decade or None,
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


def schedule_status(meta, slots, records, now):
    """History links to a mystery and decade, never to a slot ID."""
    result = {
        "scheduler": "enabled" if meta["auto"] else "disabled",
        "intention_status": "inactive",
    }
    if not slots or not meta["auto"]:
        return result
    second = int(now.timestamp())

    def active(slot, at):
        start, end, _, _ = slot
        return start <= at and (
            not meta.get("hideExpired", True)
            or not end
            or at < end
            or (at == end and end % 86400 == 86399)
        )

    current = max(
        (
            (slot[0], i)
            for i, slot in enumerate(slots)
            if slot[0] and active(slot, second)
        ),
        default=None,
    )
    if current is None:
        return result
    start, index = current
    _, _, kind, part = slots[index]
    result["intention_status"] = "ambiguous"
    if (
        meta.get("selected") != index
        or kind not in range(1, 5)
        or part not in range(1, 6)
    ):
        return result
    result["active_slot"] = index + 1
    if records is None:
        result["intention_status"] = "unavailable_data"
        return result
    result["intention_status"] = "unconfirmed"
    midnight = now.replace(hour=0, minute=0, second=0, microsecond=0).timestamp()
    for stamp, flags in struct.iter_unpack("<IB", records):
        if not max(start, midnight) <= stamp <= second or flags != (
            kind << 5 | part << 2 | 1
        ):
            continue
        if any(
            i != index and active(slot, stamp) and slot[2:] == (kind, part)
            for i, slot in enumerate(slots)
        ):
            if "matched_at" not in result:
                result["intention_status"] = "ambiguous"
            continue
        result.update(
            intention_status="matched",
            matched_at=max(stamp, result.get("matched_at", 0)),
        )
    return result


def last_intention(records, now):
    """The device timestamps the completion, even if the schedule is unavailable."""
    if not records:
        return {}
    second = int(now.timestamp())
    latest = max(
        (
            (stamp, flags)
            for stamp, flags in struct.iter_unpack("<IB", records)
            if flags & 3 == 1 and 1577836800 <= stamp <= second
        ),
        default=None,
    )
    if latest is None:
        return {}
    stamp, flags = latest
    return {
        "prayed_at": stamp,
        "prayed_set": flags >> 5,
        "prayed_part": (flags >> 2) & 7,
    }


def prayed_title(prayer, slots, titles):
    """Only suggest a name for one distinct time-bounded match in this schedule."""
    if (
        not prayer
        or prayer["prayed_set"] not in range(1, 5)
        or prayer["prayed_part"] not in range(1, 6)
    ):
        return None
    stamp = prayer["prayed_at"]
    matches = [
        titles[i]
        for i, (start, end, group, part) in enumerate(slots)
        if start
        and start <= stamp
        and (not end or stamp < end or stamp == end and end % 86400 == 86399)
        and (group, part) == (prayer["prayed_set"], prayer["prayed_part"])
    ]
    return matches[0] if len(matches) == 1 else None


async def read_schedule(client, records, now):
    meta = await read_json(client, SCHEDULE)
    total = count(meta.get("count"))
    if total is None or total > 32 or type(meta.get("auto")) is not bool:
        raise BadData
    titles = []
    slots = []
    if meta["auto"] and total:
        if not meta.get("present") or not client.services.get_characteristic(ENTRY):
            raise BadData
        for index in range(total):
            # Read cursor only. Skip descriptions. Keep unrelated titles out of the snapshot.
            if isinstance(client, HomeReader):
                data = decode_json(await client.query(8, index))
            else:
                await client.write_gatt_char(
                    ENTRY, struct.pack("<HH", index, 65535), response=True
                )
                data = await read_json(client, ENTRY)
            slot = tuple(count(data.get(k)) for k in ("start", "end", "set", "part"))
            if not data.get("present") or data.get("index") != index or None in slot:
                raise BadData
            titles.append(
                data["title"].strip()[:128]
                if isinstance(data.get("title"), str)
                else ""
            )
            slots.append(slot)
    result = schedule_status(meta, slots, records, now)
    if "active_slot" in result and titles[result["active_slot"] - 1]:
        result["intention_title"] = titles[result["active_slot"] - 1]
    title = prayed_title(last_intention(records, now), slots, titles)
    if title:
        result["prayed_title"] = title
    return result


def prayer_state(reply):
    """Report only a prayer currently observed in progress, never a menu selection."""
    flags = fields(fields(reply.get("state")).get("flags"))
    if flags.get("session_active") is False:
        return {"active_mystery": "idle"}
    if flags.get("session_active") is not True:
        return {}
    kind, part = count(flags.get("mystery_pos")), count(flags.get("mystery_part"))
    if kind not in range(1, 5) or flags.get("rosary_type") == "peace":
        return {}
    return {
        "active_mystery": SETS[kind - 1],
        "active_part": part if part in range(1, 6) else 0,
    }


# lv_battery starts at zero and the firmware samples it every 1000 ms.
# Let history and scheduler transfers cover as much of this interval as possible.
BATTERY_SETTLE = 1.25


async def confirm_battery(client, data, sampled_at, from_status, deadline):
    """Check a provisional zero before publishing the snapshot, on the same link."""
    data.pop("soc")
    clock = asyncio.get_running_loop().time
    ready = sampled_at + BATTERY_SETTLE
    # Reserve time for returning the rest of the snapshot within the session limit.
    end = max(clock(), ready) + 2.5
    if deadline is not None:
        end = min(end, deadline - 0.1)
    if end <= max(clock(), ready) or not client.is_connected:
        return
    try:
        async with asyncio.timeout_at(end):
            if (wait := ready - clock()) > 0:
                await asyncio.sleep(wait)
            if not client.is_connected:
                return
            fresh = (
                await command(client, "device.status.get")
                if from_status
                else await read_json(client, STATS)
            )
    except (BleakError, TimeoutError, OSError, BadData):
        # A failed check means unknown, never an empty battery. Preserve the
        # other readings. Cancellation and revoked access must still propagate.
        return
    level = fresh.get("soc")
    if type(level) is int and 0 <= level <= 100:
        data["soc"] = level
        for key in ("charging", "powered"):
            if type(fresh.get(key)) is bool:
                data[key] = fresh[key]


async def collect(client, *, deadline=None):
    settings = await read_json(client, SETTINGS)
    stats = await read_json(client, STATS)
    parts = (
        await read_json(client, PARTS)
        if client.services.get_characteristic(PARTS)
        else {}
    )
    status = await command(client, "device.status.get")
    sampled_at = asyncio.get_running_loop().time()
    sd = await command(client, "sd.get") if status.get("sd") == 1 else {}
    data = snapshot(settings, stats, parts, status, sd)
    try:
        data.update(prayer_state(await command(client, "state.get")))
    except (BleakError, TimeoutError, BadData):
        pass
    records = None
    if all(client.services.get_characteristic(c) for c in (H_CTRL, H_DATA, H_STATUS)):
        try:
            async with asyncio.timeout(12):
                records = await history(client)
            summary = summarize(records, dt_util.now())
            for k, v in summary.items():
                if v is not None:
                    data.setdefault(k, v)
        except (BleakError, TimeoutError, BadData):
            # History is optional. Do not claim an empty week if unavailable.
            pass
    data.update(last_intention(records, dt_util.now()))
    data["intention_status"] = "unavailable_data"
    if client.services.get_characteristic(SCHEDULE):
        try:
            async with asyncio.timeout(9):
                data.update(await read_schedule(client, records, dt_util.now()))
        except (BleakError, TimeoutError, BadData):
            pass
    if data.get("soc") == 0:
        await confirm_battery(client, data, sampled_at, "soc" in status, deadline)
    return data


async def exchange(device, token, *, pairing=False):
    """Keep the radio free for Companion, the Installer and the Dashboard."""
    async with asyncio.timeout(18):
        client = await establish_connection(
            BleakClient, device, "Smart Rosary", max_attempts=2
        )
    try:
        async with asyncio.timeout(35) as session:
            if (
                not pairing
                and client.services.get_service(HOME_SERVICE)
                and client.services.get_characteristic(HOME_READ)
            ):
                reader = HomeReader(client)
                await reader.open(token)
                return await collect(reader, deadline=session.when())
            await authorize(client, token, pairing)
            if not pairing:
                return await collect(client, deadline=session.when())
    finally:
        async with asyncio.timeout(6):
            await client.disconnect()
