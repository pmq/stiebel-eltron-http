"""
Custom integration to integrate Stiebel Eltron ISG without Modbus with Home Assistant.

For more details about this integration, please refer to
https://github.com/pmq/stiebel_eltron_http
"""

from __future__ import annotations

from datetime import timedelta
from typing import TYPE_CHECKING

import aiohttp
from homeassistant.const import CONF_HOST, CONF_PASSWORD, CONF_USERNAME, Platform
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.aiohttp_client import async_create_clientsession
from homeassistant.loader import async_get_loaded_integration

from .const import DOMAIN, LOGGER
from .coordinator import StiebelEltronHttpDataUpdateCoordinator
from .data import StiebelEltronHttpConfigEntry, StiebelEltronHttpData
from .isg_values import BINARY_SENSOR_DESCRIPTIONS
from .scrapper import StiebelEltronScrapingClient

if TYPE_CHECKING:
    from homeassistant.core import HomeAssistant

PLATFORMS: list[Platform] = [
    Platform.BINARY_SENSOR,
    Platform.SENSOR,
]


async def async_setup_entry(
    hass: HomeAssistant,
    entry: StiebelEltronHttpConfigEntry,
) -> bool:
    """Set up this integration using UI."""
    _async_migrate_status_sensors(hass, entry)

    coordinator = StiebelEltronHttpDataUpdateCoordinator(
        hass=hass,
        logger=LOGGER,
        config_entry=entry,
        name=DOMAIN,
        update_interval=timedelta(minutes=1),
    )

    entry.runtime_data = StiebelEltronHttpData(
        client=StiebelEltronScrapingClient(
            host=entry.data[CONF_HOST],
            # own cookie jar: the ISG login is a session cookie of an IP host
            session=async_create_clientsession(
                hass, cookie_jar=aiohttp.CookieJar(unsafe=True)
            ),
            username=entry.data.get(CONF_USERNAME),
            password=entry.data.get(CONF_PASSWORD),
        ),
        integration=async_get_loaded_integration(hass, entry.domain),
        coordinator=coordinator,
    )

    await coordinator.async_config_entry_first_refresh()

    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    entry.async_on_unload(entry.add_update_listener(async_reload_entry))

    return True


async def async_unload_entry(
    hass: HomeAssistant,
    entry: StiebelEltronHttpConfigEntry,
) -> bool:
    """Handle removal of an entry."""
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)


async def async_reload_entry(
    hass: HomeAssistant,
    entry: StiebelEltronHttpConfigEntry,
) -> None:
    """Reload config entry."""
    await hass.config_entries.async_reload(entry.entry_id)


def _async_migrate_status_sensors(
    hass: HomeAssistant, entry: StiebelEltronHttpConfigEntry
) -> None:
    """
    Remove the on/off status entities of the sensor platform.

    Up to v1.7.0 compressor, heaters and defrost were sensor entities with an
    on/off state. They are binary sensors now; the binary sensor platform
    creates them again under the same unique IDs.
    """
    registry = er.async_get(hass)
    for description in BINARY_SENSOR_DESCRIPTIONS:
        unique_id = f"{entry.entry_id}_{description.key}"
        if entity_id := registry.async_get_entity_id("sensor", DOMAIN, unique_id):
            LOGGER.info("Migrating %s to a binary sensor", entity_id)
            registry.async_remove(entity_id)
