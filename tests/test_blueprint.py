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
