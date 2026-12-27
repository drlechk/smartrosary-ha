from datetime import timedelta
from pathlib import Path

import pytest
from homeassistant.components.automation.config import PLATFORM_SCHEMA
from homeassistant.components.blueprint.models import Blueprint, BlueprintInputs
from homeassistant.components.blueprint.schemas import BLUEPRINT_SCHEMA
from homeassistant.core import HomeAssistant
from homeassistant.util import dt, yaml


@pytest.mark.asyncio
async def test_reminder(tmp_path):
    hass = HomeAssistant(str(tmp_path))
    sensor = "sensor.rosary_last_sync"
    path = Path(__file__).parents[1] / "blueprints/smartrosary-reminder.yaml"
    blueprint = Blueprint(
        yaml.load_yaml(str(path)), schema=BLUEPRINT_SCHEMA, expected_domain="automation"
    )
    instance = BlueprintInputs(
        blueprint, {"use_blueprint": {"path": str(path), "input": {"rosary": sensor}}}
    )
    config = instance.async_substitute()
    PLATFORM_SCHEMA(config)
    assert config["triggers"][0]["at"] == "20:00:00"
    from homeassistant.helpers.template import Template

    variables = config["variables"].copy()
    template = Template(variables.pop("reminder"), hass)
    now = dt.utcnow()
    for stamp, status, expected in [
        (None, None, "missing"),
        (now - timedelta(days=1), "matched", "missing"),
        (now, "matched", None),
        (now, "inactive", None),
        (now, "unconfirmed", "pending"),
        (now, "ambiguous", "unclear"),
        (now, None, "unclear"),
    ]:
        hass.states.async_set(
            sensor,
            stamp.isoformat() if stamp else "unknown",
            {"smartrosary": {"intention_status": status}},
        )
        assert template.async_render(variables, parse_result=False).strip() == (
            variables[expected] if expected else ""
        )
    from homeassistant.core import callback
    from homeassistant.helpers.script import Script

    calls = []

    @callback
    def notify(call):
        calls.append((call.service, call.data))

    for action in ["create", "dismiss"]:
        hass.services.async_register("persistent_notification", action, notify)
    script = Script(hass, PLATFORM_SCHEMA(config)["actions"], "rosary", "automation")
    for mode in ["unconfirmed", "matched"]:
        hass.states.async_set(
            sensor, now.isoformat(), {"smartrosary": {"intention_status": mode}}
        )
        await script.async_run(
            {
                **variables,
                "reminder": template.async_render(variables, parse_result=False),
            }
        )
    assert [s for s, _ in calls] == ["create", "dismiss"]
    assert calls[0][1]["message"] == variables["pending"]


@pytest.mark.asyncio
async def test_lighting_and_battery(tmp_path):
    from homeassistant.core import State
    from homeassistant.helpers.template import Template

    hass = HomeAssistant(str(tmp_path))

    def example(name, inputs):
        path = Path(__file__).parents[1] / f"blueprints/smartrosary-{name}.yaml"
        blueprint = Blueprint(
            yaml.load_yaml(str(path)),
            schema=BLUEPRINT_SCHEMA,
            expected_domain="automation",
        )
        config = BlueprintInputs(
            blueprint, {"use_blueprint": {"path": str(path), "input": inputs}}
        ).async_substitute()
        PLATFORM_SCHEMA(config)
        return config

    battery = example("battery", {"battery": "sensor.battery"})
    assert battery["triggers"][0]["below"] == 20
    sensor = "sensor.last_sync"
    light = example("light", {"rosary": sensor, "lamp": "light.hall"})
    assert light["actions"][0]["target"]["entity_id"] == "light.hall"
    assert light["actions"][0]["data"]["brightness_pct"] == 35
    template = Template(light["conditions"][0]["value_template"], hass)
    now = dt.utcnow()

    def check(new, old=None, delay=0, **override):
        def sample(data, age):
            return State(
                sensor,
                (now - timedelta(seconds=age)).isoformat(),
                {"smartrosary": data},
            )

        trig = {
            "from_state": sample(old or {}, delay + 60),
            "to_state": sample({"sync": "saved", **new}, delay),
        }
        value = template.async_render(
            {**light["variables"], **override, "trigger": trig}, parse_result=False
        )
        return value.strip().lower() == "true"

    active = {"active_mystery": "luminous", "active_part": 3}
    assert check(active) and check(active, part=3)
    assert (
        not check(active, part=1)
        and not check(active, active)
        and not check(active, delay=300)
    )
    assert not check({"active_mystery": "idle"}) and not check({})
    assert check(active, {"active_mystery": "luminous", "active_part": 2}, part=3)
    done = {
        "completed_decade": {
            "at": int(now.timestamp()) - 10,
            "group": "luminous",
            "part": 4,
        }
    }
    assert check(done, timing="completed", part=4)
    assert not check(done, done, timing="completed") and not check(
        done, timing="completed", part=3
    )
    done["completed_decade"]["at"] -= 3600
    assert not check(done, timing="completed")
