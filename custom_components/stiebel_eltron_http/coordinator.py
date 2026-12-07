"""DataUpdateCoordinator for Stiebel Eltron ISG without Modbus."""

from __future__ import annotations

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


def controller_label(device_data: dict[str, Any]) -> str | None:
    """Return the heat pump manager software as shown on the device page."""
    version = device_data.get(CONTROLLER_VERSION_KEY)
    return f"WPM {version}" if version else None


class StiebelEltronHttpDataUpdateCoordinator(DataUpdateCoordinator[dict[str, Any]]):
    """Class to manage refreshing data using the scraping client."""

    config_entry: StiebelEltronHttpConfigEntry
    device_data: dict[str, Any]

    async def _async_setup(self) -> None:
        """
        Read the MAC address once, before the first update.

        The software versions follow from Diagnosis > System, which the
        updates read anyway (see :meth:`_async_refresh_versions`).
        """
        await super()._async_setup()

        try:
            self.device_data = (
                await self.config_entry.runtime_data.client.async_get_mac_address()
            )
        except StiebelEltronScrapingClientAuthenticationError as exception:
            raise ConfigEntryAuthFailed(exception) from exception
        except StiebelEltronScrapingClientError as exception:
            raise UpdateFailed(exception) from exception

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
        """Show changed software versions (update, booted ISG) on the device."""
        versions = self.config_entry.runtime_data.client.versions()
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
