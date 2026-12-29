"""Light platform for LeMesh lights."""

from __future__ import annotations

import logging

from homeassistant.components.light import (
    ATTR_BRIGHTNESS,
    ATTR_COLOR_TEMP_KELVIN,
    ColorMode,
    LightEntity,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import (
    BRIGHTNESS_MAX,
    BRIGHTNESS_MIN,
    CONF_DID,
    CONF_MODEL,
    CONF_NAME,
    DOMAIN,
    KELVIN_MAX,
    KELVIN_MIN,
    MANUFACTURER,
    PROP_BRIGHTNESS,
    PROP_COLOR_TEMP,
    PROP_ON,
)
from .coordinator import LeMeshCoordinator

_LOGGER = logging.getLogger(__name__)


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    coordinator: LeMeshCoordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities([LeMeshLight(coordinator, entry)])


def _clamp(value: float, low: float, high: float) -> float:
    return max(low, min(high, value))


class LeMeshLight(CoordinatorEntity[LeMeshCoordinator], LightEntity):
    """A LeMesh tunable-white / colour-temperature lamp."""

    _attr_has_entity_name = True
    _attr_name = None
    _attr_color_mode = ColorMode.COLOR_TEMP
    _attr_supported_color_modes = {ColorMode.COLOR_TEMP}
    _attr_min_color_temp_kelvin = KELVIN_MIN
    _attr_max_color_temp_kelvin = KELVIN_MAX

    def __init__(self, coordinator: LeMeshCoordinator, entry: ConfigEntry) -> None:
        super().__init__(coordinator)
        self._attr_unique_id = f"lemesh_light_{entry.data.get(CONF_DID)}"
        self._attr_device_info = {
            "identifiers": {(DOMAIN, entry.data.get(CONF_DID) or coordinator.ip)},
            "manufacturer": MANUFACTURER,
            "model": entry.data.get(CONF_MODEL),
            "name": entry.data.get(CONF_NAME),
            "configuration_url": f"http://{coordinator.ip}",
        }

    @property
    def is_on(self) -> bool:
        return bool(self.coordinator.value(PROP_ON, False))

    @property
    def brightness(self) -> int | None:
        raw = self.coordinator.value(PROP_BRIGHTNESS)
        if raw is None:
            return None
        percent = _clamp(float(raw), BRIGHTNESS_MIN, BRIGHTNESS_MAX)
        return round(percent * 255 / BRIGHTNESS_MAX)

    @property
    def color_temp_kelvin(self) -> int | None:
        raw = self.coordinator.value(PROP_COLOR_TEMP)
        if raw is None:
            return None
        return int(_clamp(float(raw), KELVIN_MIN, KELVIN_MAX))

    async def async_turn_on(self, **kwargs) -> None:
        entries = []
        if ATTR_BRIGHTNESS in kwargs:
            ha_value = kwargs[ATTR_BRIGHTNESS]
            percent = _clamp(round(ha_value * BRIGHTNESS_MAX / 255), BRIGHTNESS_MIN, BRIGHTNESS_MAX)
            entries.append((*PROP_BRIGHTNESS, int(percent)))
        if ATTR_COLOR_TEMP_KELVIN in kwargs:
            kelvin = _clamp(int(kwargs[ATTR_COLOR_TEMP_KELVIN]), KELVIN_MIN, KELVIN_MAX)
            entries.append((*PROP_COLOR_TEMP, int(kelvin)))
        if not self.is_on:
            entries.append((*PROP_ON, True))
        elif not entries:
            return
        await self.coordinator.async_apply(entries)

    async def async_turn_off(self, **kwargs) -> None:
        if not self.is_on:
            return
        await self.coordinator.async_apply([(*PROP_ON, False)])
