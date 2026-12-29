"""Scene mode select entity for LeMesh lights."""

from __future__ import annotations

import logging

from homeassistant.components.select import SelectEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import (
    CONF_DID,
    CONF_MODEL,
    CONF_NAME,
    DOMAIN,
    MANUFACTURER,
    MODE_NAMES,
    MODE_OPTIONS,
    MODE_VALUE_BY_NAME,
    PROP_MODE,
)
from .coordinator import LeMeshCoordinator

_LOGGER = logging.getLogger(__name__)


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    coordinator: LeMeshCoordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities([LeMeshModeSelect(coordinator, entry)])


class LeMeshModeSelect(CoordinatorEntity[LeMeshCoordinator], SelectEntity):
    """Scene mode of a LeMesh lamp."""

    _attr_has_entity_name = True
    _attr_name = "情景模式"
    _attr_options = MODE_OPTIONS
    _attr_icon = "mdi:palette-outline"

    def __init__(self, coordinator: LeMeshCoordinator, entry: ConfigEntry) -> None:
        super().__init__(coordinator)
        self._attr_unique_id = f"lemesh_light_{entry.data.get(CONF_DID)}_mode"
        self._attr_device_info = {
            "identifiers": {(DOMAIN, entry.data.get(CONF_DID) or coordinator.ip)},
            "manufacturer": MANUFACTURER,
            "model": entry.data.get(CONF_MODEL),
            "name": entry.data.get(CONF_NAME),
            "configuration_url": f"http://{coordinator.ip}",
        }

    @property
    def current_option(self) -> str | None:
        raw = self.coordinator.value(PROP_MODE)
        if raw is None:
            return None
        try:
            return MODE_NAMES.get(int(raw))
        except (TypeError, ValueError):
            return None

    async def async_select_option(self, option: str) -> None:
        value = MODE_VALUE_BY_NAME.get(option)
        if value is None:
            _LOGGER.warning("Unknown LeMesh scene mode %s", option)
            return
        await self.coordinator.async_apply([(*PROP_MODE, value)])
