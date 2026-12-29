"""Data coordinator for LeMesh lights."""

from __future__ import annotations

import logging
from datetime import timedelta

from homeassistant.core import HomeAssistant
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .const import DEFAULT_SCAN_INTERVAL, DEFAULT_TIMEOUT, DOMAIN, READ_PROPS
from .miio_core import MiioError, MiioLocal

_LOGGER = logging.getLogger(__name__)


def _as_timedelta(value) -> timedelta:
    """Return a timedelta; tolerate a bare number of seconds for safety."""
    if isinstance(value, timedelta):
        return value
    if isinstance(value, (int, float)):
        return timedelta(seconds=value)
    raise TypeError(f"update_interval must be a timedelta, got {type(value).__name__}")


class LeMeshCoordinator(DataUpdateCoordinator[dict]):
    """Poll a single LeMesh light over the local miIO protocol."""

    def __init__(self, hass: HomeAssistant, ip: str, token: str, did: str) -> None:
        super().__init__(
            hass,
            _LOGGER,
            name=f"{DOMAIN} {ip}",
            update_interval=_as_timedelta(DEFAULT_SCAN_INTERVAL),
        )
        self.ip = ip
        self.token = token
        self.did = did
        self._client = MiioLocal(ip, token, timeout=DEFAULT_TIMEOUT, did=did)

    def _read_sync(self) -> dict:
        return self._client.get_properties(READ_PROPS)

    def _write_sync(self, entries) -> list:
        return self._client.set_properties(entries)

    async def _async_update_data(self) -> dict:
        try:
            return await self.hass.async_add_executor_job(self._read_sync)
        except MiioError as err:
            raise UpdateFailed(str(err)) from err

    async def async_apply(self, entries) -> None:
        """Write MIoT properties, then refresh state."""
        await self.hass.async_add_executor_job(self._write_sync, list(entries))
        await self.async_request_refresh()

    def value(self, key, default=None):
        if not self.data:
            return default
        return self.data.get(key, default)
