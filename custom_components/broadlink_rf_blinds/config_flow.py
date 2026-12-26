"""Select an existing BroadLink remote and previously learned command names."""
import probatio as vol
from homeassistant import config_entries
from homeassistant.helpers import selector
from homeassistant.helpers import entity_registry as er

from . import DOMAIN

DEFAULTS = {"device": "blind", "up": "up", "down": "down", "stop": "stop"}


class BlindFlow(config_entries.ConfigFlow, domain=DOMAIN):
    VERSION = 1

    async def async_step_user(self, user_input=None):
        return await self._form("user", user_input)

    async def async_step_reconfigure(self, user_input=None):
        return await self._form("reconfigure", user_input)

    async def _form(self, step, data):
        old = self._get_reconfigure_entry() if step == "reconfigure" else None
        values = {k: v for k, v in old.data.items() if v is not None} if old else {}
        errors = {}
        if data is not None:
            data = dict(data)
            for key in ("name", *DEFAULTS):
                data[key] = data[key].strip()
            values.update(data)
            remote = er.async_get(self.hass).async_get(data["remote"])
            if not remote or remote.platform != "broadlink":
                errors["remote"] = "remote"
            elif any(not data[k] or len(data[k]) > 80 or data[k].startswith("b64:") for k in ("name", *DEFAULTS)):
                errors["base"] = "names"
            elif len({data[k] for k in ("up", "down", "stop")}) != 3:
                errors["base"] = "names"
            elif ("rise" in data) != ("fall" in data):
                errors["base"] = "pair"
            elif "rise" in data and data["delay"] + 0.25 >= min(data["rise"], data["fall"]):
                errors["delay"] = "timing"
            elif old and old.state == config_entries.ConfigEntryState.LOADED and old.runtime_data.busy:
                errors["base"] = "moving"
            elif any(e != old and e.data["remote"] == data["remote"] and
                     e.data["device"] == data["device"] and
                     {data[k] for k in ("up", "down", "stop")} &
                     {e.data[k] for k in ("up", "down", "stop")}
                     for e in self._async_current_entries()):
                errors["base"] = "duplicate"
            elif old:
                return self.async_update_reload_and_abort(old, title=data["name"], data_updates=data | {"rise": data.get("rise"), "fall": data.get("fall")})
            else:
                return self.async_create_entry(title=data["name"], data=data)
        fields = {
            vol.Required("name", default=values.get("name", "")): str,
            vol.Required("remote"): selector.EntitySelector(
                selector.EntitySelectorConfig(domain="remote", integration="broadlink")
            ),
        }
        for key, default in DEFAULTS.items():
            field = vol.Required(key, default=values.get(key, default)) if key == "delay" else vol.Optional(key)
            fields[field] = str
        fields[vol.Optional("restore", default=values.get("restore", False))] = bool
        for key, low, high, default in (("rise", 1, 300, 20), ("fall", 1, 300, 20), ("delay", 0, 5, 0)):
            field = vol.Required(key, default=values.get(key, default)) if key == "delay" else vol.Optional(key)
            fields[field] = selector.NumberSelector(
                selector.NumberSelectorConfig(min=low, max=high, step=0.05, mode="box", unit_of_measurement="s")
            )
        return self.async_show_form(step_id=step, errors=errors,
            data_schema=self.add_suggested_values_to_schema(vol.Schema(fields), values))
