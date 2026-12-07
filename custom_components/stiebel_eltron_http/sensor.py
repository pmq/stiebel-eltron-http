"""Sensor platform for Stiebel Eltron ISG without Modbus."""

from __future__ import annotations

from typing import TYPE_CHECKING

from homeassistant.components.sensor import SensorEntity
from homeassistant.core import callback

from .entity import StiebelEltronHttpEntity, async_add_seen_entities
from .isg_values import SENSOR_DESCRIPTIONS

if TYPE_CHECKING:
    from homeassistant.core import HomeAssistant
    from homeassistant.helpers.entity_platform import AddEntitiesCallback

    from .data import StiebelEltronHttpConfigEntry

# All entities are updated by one coordinator, the platform itself does no I/O
PARALLEL_UPDATES = 0


async def async_setup_entry(
    hass: HomeAssistant,
    entry: StiebelEltronHttpConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up the sensor platform."""
    async_add_seen_entities(
        hass, entry, async_add_entities, SENSOR_DESCRIPTIONS, StiebelEltronHttpSensor
    )


class StiebelEltronHttpSensor(StiebelEltronHttpEntity, SensorEntity):
    """A numeric value of the ISG."""

    def __init__(self, *args: object, **kwargs: object) -> None:
        """Initialize the sensor with the value already fetched."""
        super().__init__(*args, **kwargs)  # type: ignore[arg-type]
        self._attr_native_value = self.native_value_from_coordinator

    @callback
    def _handle_coordinator_update(self) -> None:
        """Handle updated data from the coordinator."""
        self._attr_native_value = self.native_value_from_coordinator
        super()._handle_coordinator_update()
