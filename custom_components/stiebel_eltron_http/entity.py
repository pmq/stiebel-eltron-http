"""StiebelEltronHttpEntity class."""

from __future__ import annotations

from typing import TYPE_CHECKING

from homeassistant.const import CONF_HOST, CONF_NAME
from homeassistant.core import callback
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.device_registry import CONNECTION_NETWORK_MAC, DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import HW_VERSION_KEY, MAC_ADDRESS_KEY, SW_VERSION_KEY
from .coordinator import StiebelEltronHttpDataUpdateCoordinator

if TYPE_CHECKING:
    from collections.abc import Callable, Iterable

    from homeassistant.core import HomeAssistant
    from homeassistant.helpers.entity import EntityDescription
    from homeassistant.helpers.entity_platform import AddEntitiesCallback

    from .data import StiebelEltronHttpConfigEntry


class StiebelEltronHttpEntity(
    CoordinatorEntity[StiebelEltronHttpDataUpdateCoordinator],
):
    """Base entity: one value of the ISG, updated by the coordinator."""

    _attr_has_entity_name = True

    def __init__(
        self,
        coordinator: StiebelEltronHttpDataUpdateCoordinator,
        entity_description: EntityDescription,
    ) -> None:
        """Initialize entity."""
        super().__init__(coordinator)
        self.entity_description = entity_description
        entry = coordinator.config_entry
        self._attr_unique_id = f"{entry.entry_id}_{entity_description.key}"
        self._attr_device_info = DeviceInfo(
            configuration_url=f"http://{entry.data[CONF_HOST]}",
            connections={
                (CONNECTION_NETWORK_MAC, coordinator.device_data[MAC_ADDRESS_KEY])
            },
            identifiers={(entry.domain, entry.entry_id)},
            manufacturer="Stiebel Eltron",
            model="Internet Service Gateway (ISG)",
            # A user-given name (e.g. the site) keeps several ISGs apart and
            # yields readable entity IDs; default unchanged for existing setups
            name=entry.data.get(CONF_NAME) or "Stiebel Eltron ISG",
            sw_version=coordinator.device_data.get(SW_VERSION_KEY),
            # software of WPM, heat pump, FES and FET, e.g. "WPM 449.11 · WP 445.3"
            hw_version=coordinator.device_data.get(HW_VERSION_KEY),
        )

        self._update_from_coordinator()

    @property
    def native_value_from_coordinator(self) -> float | str | bool | None:
        """Return this entity's current value, None if the ISG hides it."""
        return (self.coordinator.data or {}).get(self.entity_description.key)

    def _update_from_coordinator(self) -> None:
        """Take over the value of the latest update (implemented per platform)."""
        raise NotImplementedError

    @callback
    def _handle_coordinator_update(self) -> None:
        """Handle updated data from the coordinator."""
        self._update_from_coordinator()
        super()._handle_coordinator_update()


def async_add_seen_entities(  # noqa: PLR0913
    hass: HomeAssistant,
    entry: StiebelEltronHttpConfigEntry,
    async_add_entities: AddEntitiesCallback,
    descriptions: Iterable[EntityDescription],
    entity_factory: Callable[
        [StiebelEltronHttpDataUpdateCoordinator, EntityDescription],
        StiebelEltronHttpEntity,
    ],
    *,
    is_seen: Callable[[float | str | bool], bool] = lambda value: value is not None,
    always_seen: Callable[[EntityDescription, dict], bool] = lambda *_: False,
) -> None:
    """
    Add an entity once its value has been seen.

    What an ISG shows depends on model, controller and operating state (e.g.
    no room sensor, no heat source pump). An entity is created once its value
    was seen now, in an earlier run (it is in the entity registry) or later
    on; while the ISG does not show the row, the entity reports "unknown".
    ``is_seen`` decides what counts as seen (binary sensors: having been on),
    ``always_seen`` marks descriptions (given the values that were read) that
    count as seen once shown at all.
    """
    coordinator = entry.runtime_data.coordinator
    registry = er.async_get(hass)
    known_unique_ids = {
        entity.unique_id
        for entity in er.async_entries_for_config_entry(registry, entry.entry_id)
    }
    pending = {description.key: description for description in descriptions}

    @callback
    def _async_add() -> None:
        data = coordinator.data or {}
        new_entities = []
        for key, description in list(pending.items()):
            unique_id = f"{entry.entry_id}_{key}"
            value = data.get(key)
            if (
                is_seen(value)
                or (value is not None and always_seen(description, data))
                or unique_id in known_unique_ids
            ):
                del pending[key]
                new_entities.append(entity_factory(coordinator, description))
        if new_entities:
            async_add_entities(new_entities)

    _async_add()
    entry.async_on_unload(coordinator.async_add_listener(_async_add))
