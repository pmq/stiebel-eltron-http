"""Binary sensor platform for Stiebel Eltron ISG without Modbus."""

from __future__ import annotations

from typing import TYPE_CHECKING

from homeassistant.components.binary_sensor import BinarySensorEntity
from homeassistant.core import callback

from .entity import StiebelEltronHttpEntity, async_add_seen_entities
from .isg_values import BINARY_SENSOR_DESCRIPTIONS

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
    """Set up the binary sensor platform."""
    async_add_seen_entities(
        hass,
        entry,
        async_add_entities,
        BINARY_SENSOR_DESCRIPTIONS,
        StiebelEltronHttpBinarySensor,
        # status pages list "on" items only: an item that was never on (e.g.
        # defrost on a brine heat pump) may not exist on this model at all
        is_seen=lambda value: value is True,
    )


class StiebelEltronHttpBinarySensor(StiebelEltronHttpEntity, BinarySensorEntity):
    """An on/off item of an ISG status page."""

    def __init__(self, *args: object, **kwargs: object) -> None:
        """Initialize the binary sensor with the value already fetched."""
        super().__init__(*args, **kwargs)  # type: ignore[arg-type]
        self._attr_is_on = self.native_value_from_coordinator

    @callback
    def _handle_coordinator_update(self) -> None:
        """Handle updated data from the coordinator."""
        self._attr_is_on = self.native_value_from_coordinator
        super()._handle_coordinator_update()
