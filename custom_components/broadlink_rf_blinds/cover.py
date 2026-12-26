"""Estimated RF covers with a per-transmitter queue."""
import asyncio
from time import monotonic

from homeassistant.components.cover import CoverDeviceClass, CoverEntity, CoverEntityFeature
from homeassistant.const import EVENT_HOMEASSISTANT_STOP
from homeassistant.core import callback
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.event import async_call_later

from homeassistant.helpers.storage import Store

from . import DOMAIN
from .motion import plan


async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities([entry.runtime_data])


class TimedBlind(CoverEntity):
    _attr_should_poll = False
    _attr_assumed_state = True
    _attr_device_class = CoverDeviceClass.BLIND
    _attr_supported_features = (
        CoverEntityFeature.OPEN | CoverEntityFeature.CLOSE |
        CoverEntityFeature.STOP | CoverEntityFeature.SET_POSITION
    )

    def __init__(self, hass, entry):
        self.cfg = entry.data
        self.timed = bool(self.cfg.get("rise") and self.cfg.get("fall"))
        self.vacation = None
        self.snapshot = Store(hass, 1, f"{DOMAIN}.{entry.entry_id}")
        if not self.timed:
            self._attr_supported_features &= ~CoverEntityFeature.SET_POSITION
        self._attr_name = entry.title
        self._attr_unique_id = entry.entry_id
        self._attr_device_info = {"identifiers": {(DOMAIN, entry.entry_id)}, "name": entry.title}
        self.bus = hass.data.setdefault(DOMAIN, {}).setdefault(
            self.cfg["remote"], asyncio.Lock())
        self.guard = asyncio.Lock()
        self.pos = self.motion = self.cancel = None
        self.started = 0.0
        self.fault = False
        self.closedown = False

    @property
    def busy(self):
        return self.motion is not None or self.guard.locked()

    @property
    def current_cover_position(self):
        p = self.motion.at(monotonic() - self.started) if self.motion else self.pos
        return round(p) if p is not None else None

    @property
    def is_closed(self):
        p = self.current_cover_position
        return None if p is None else p == 0

    @property
    def is_opening(self):
        return self.motion is not None and self.motion.rate > 0

    @property
    def is_closing(self):
        return self.motion is not None and self.motion.rate < 0

    @property
    def extra_state_attributes(self):
        return {"estimated": True, "calibrated": self.timed, "command_failed": self.fault}

    async def async_added_to_hass(self):
        await super().async_added_to_hass()
        saved = await self.snapshot.async_load()
        if saved is not None:
            await self.snapshot.async_remove()
            if self.timed and self.cfg.get("restore") and 0 <= saved["position"] <= 100:
                self.pos = saved["position"]
        self.async_on_remove(self.hass.bus.async_listen_once(
            EVENT_HOMEASSISTANT_STOP, self._shutdown))

    async def _shutdown(self, event):
        self.closedown = True
        async with self.guard:
            if self.motion:
                await self._stop()
            elif (event is not None and self.timed and self.cfg.get("restore")
                  and self.pos is not None and not self.fault):
                await self.snapshot.async_save({"position": self.pos})

    async def async_will_remove_from_hass(self):
        await self._shutdown(None)
        await super().async_will_remove_from_hass()

    def _clear(self):
        if self.cancel:
            self.cancel()
        self.motion = self.cancel = None

    async def _send(self, key):
        try:
            async with self.bus:
                if not self.hass.states.is_state(self.cfg["remote"], "on"):
                    raise HomeAssistantError("BroadLink unavailable")
                async with asyncio.timeout(10):
                    await self.hass.services.async_call(
                        "remote", "send_command",
                        {"entity_id": self.cfg["remote"], "device": self.cfg["device"],
                         "command": [self.cfg[key]]}, blocking=True)
        except (Exception, asyncio.CancelledError) as exc:
            self._clear()
            self.pos = None
            self.fault = True
            self.async_write_ha_state()
            self.hass.bus.async_fire("broadlink_rf_blinds_error",
                {"entity_id": self.entity_id, "operation": key})
            if isinstance(exc, asyncio.CancelledError):
                raise
            raise HomeAssistantError("RF command failed. Check the blind and reset its reference.") from None

    async def _stop(self):
        move = self.motion
        self._clear()
        await self._send("stop")
        if move:
            self.pos = move.at(monotonic() - self.started + self.cfg["delay"])
        self.async_write_ha_state()

    async def async_stop_cover(self, **kwargs):
        async with self.guard:
            await self._stop()

    async def async_open_cover(self, **kwargs):
        await self._go(100)

    async def async_close_cover(self, **kwargs):
        await self._go(0)

    async def async_set_cover_position(self, **kwargs):
        await self._go(kwargs["position"])

    async def reference(self, position):
        async with self.guard:
            if self.motion:
                raise HomeAssistantError("Stop before setting a reference")
            self.pos = position
            self.fault = False
            self.async_write_ha_state()

    async def _go(self, target):
        async with self.guard:
            if self.vacation is not False:
                raise HomeAssistantError("Vacation lock active or unavailable")
            if self.closedown:
                raise HomeAssistantError("Shutting down")
            if self.motion:
                if target == self.motion.target:
                    return
                raise HomeAssistantError("Stop before changing direction or target")
            if not self.timed:
                if target not in (0, 100):
                    raise HomeAssistantError("Set both travel times first")
                await self._send("up" if target else "down")
                self.pos = None
                self.fault = False
                self.async_write_ha_state()
                return
            cfg = self.cfg
            try:
                move = plan(self.pos, target, cfg["rise"], cfg["fall"], cfg["delay"])
            except ValueError as exc:
                raise HomeAssistantError(str(exc)) from exc
            if move is None:
                return
            await self._send("up" if move.rate > 0 else "down")
            self.started = monotonic()
            self.motion = move
            self.fault = False
            self._tick(move)

    @callback
    def _tick(self, move):
        if move is not self.motion:
            return
        remaining = move.duration - move.brake - (monotonic() - self.started)
        self.async_write_ha_state()
        if remaining <= 0:
            self.hass.async_create_task(self._finish(move))
        else:
            @callback
            def tick(now):
                self._tick(move)
            self.cancel = async_call_later(self.hass, min(1, remaining), tick)

    async def _finish(self, move):
        async with self.guard:
            if move is not self.motion:
                return
            if move.target not in (0, 100):
                await self._stop()
            else:
                self._clear()
                self.pos = move.target
                self.async_write_ha_state()
