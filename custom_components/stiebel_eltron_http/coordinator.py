"""DataUpdateCoordinator for Stiebel Eltron ISG without Modbus."""

from __future__ import annotations

import time
from typing import TYPE_CHECKING, Any

from homeassistant.exceptions import ConfigEntryAuthFailed
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .const import CONTROLLER_VERSION_KEY, DOMAIN, LOGGER, SW_VERSION_KEY
from .scrapper import (
    StiebelEltronScrapingClientAuthenticationError,
    StiebelEltronScrapingClientError,
)

if TYPE_CHECKING:
    from .data import StiebelEltronHttpConfigEntry

# Software versions are read again this often (firmware updates), and every
# few minutes while still unknown (ISG or heat pump manager still booting)
VERSION_REFRESH_INTERVAL = 6 * 3600  # seconds
VERSION_RETRY_INTERVAL = 600  # seconds


def controller_label(device_data: dict[str, Any]) -> str | None:
    """Return the heat pump manager software as shown on the device page."""
    version = device_data.get(CONTROLLER_VERSION_KEY)
    return f"WPM {version}" if version else None


class StiebelEltronHttpDataUpdateCoordinator(DataUpdateCoordinator[dict[str, Any]]):
    """Class to manage refreshing data using the scraping client."""

    config_entry: StiebelEltronHttpConfigEntry
    device_data: dict[str, Any]
    _versions_read_at: float = 0.0

    async def _async_setup(self) -> None:
        """Read MAC address and software versions once, before the first update."""
        await super()._async_setup()

        try:
            self.device_data = (
                await self.config_entry.runtime_data.client.async_get_device_info()
            )
        except StiebelEltronScrapingClientAuthenticationError as exception:
            raise ConfigEntryAuthFailed(exception) from exception
        except StiebelEltronScrapingClientError as exception:
            raise UpdateFailed(exception) from exception

        self._versions_read_at = time.monotonic()
        LOGGER.debug("First scraping from Stiebel Eltron ISG: %s", self.device_data)

    async def _async_update_data(self) -> dict[str, Any]:
        """Update data via the scraping client."""
        try:
            newest_data = await self.config_entry.runtime_data.client.async_fetch_all()
        except StiebelEltronScrapingClientAuthenticationError as exception:
            raise ConfigEntryAuthFailed(exception) from exception
        except StiebelEltronScrapingClientError as exception:
            raise UpdateFailed(exception) from exception

        await self._async_refresh_versions()
        return newest_data

    async def _async_refresh_versions(self) -> None:
        """Read the software versions again and show changes on the device."""
        complete = SW_VERSION_KEY in self.device_data and (
            CONTROLLER_VERSION_KEY in self.device_data
        )
        interval = VERSION_REFRESH_INTERVAL if complete else VERSION_RETRY_INTERVAL
        if time.monotonic() - self._versions_read_at < interval:
            return
        self._versions_read_at = time.monotonic()

        try:
            versions = await self.config_entry.runtime_data.client.async_get_versions()
        except StiebelEltronScrapingClientError as exception:
            LOGGER.debug("Could not read the software versions: %s", exception)
            return

        changed = {
            key: value
            for key, value in versions.items()
            if self.device_data.get(key) != value
        }
        if not changed:
            return
        LOGGER.debug("Software versions changed: %s", changed)
        self.device_data = {**self.device_data, **changed}

        registry = dr.async_get(self.hass)
        if device := registry.async_get_device(
            identifiers={(DOMAIN, self.config_entry.entry_id)}
        ):
            registry.async_update_device(
                device.id,
                sw_version=self.device_data.get(SW_VERSION_KEY),
                hw_version=controller_label(self.device_data),
            )
