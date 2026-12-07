"""Sensor platform for Stiebel Eltron ISG without Modbus."""

from __future__ import annotations

from typing import TYPE_CHECKING

from homeassistant.components.sensor import SensorEntity, SensorStateClass

from .entity import StiebelEltronHttpEntity, async_add_seen_entities
from .isg_values import SENSOR_DESCRIPTIONS

if TYPE_CHECKING:
    from homeassistant.core import HomeAssistant
    from homeassistant.helpers.entity_platform import AddEntitiesCallback

    from .data import StiebelEltronHttpConfigEntry

# All entities are updated by one coordinator, the platform itself does no I/O
PARALLEL_UPDATES = 0

# a drop of a total_increasing value by less than this is noise, not a reset
COUNTER_JITTER = 0.9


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

    def _update_from_coordinator(self) -> None:
        """Take over the value, keeping daily counters monotonic."""
        new_value = self.native_value_from_coordinator
        old_value = getattr(self, "_attr_native_value", None)
        if (
            self.entity_description.state_class == SensorStateClass.TOTAL_INCREASING
            and isinstance(new_value, float)
            and isinstance(old_value, float)
            and old_value * COUNTER_JITTER < new_value < old_value
        ):
            # The ISG recomputes daily counters and they can dip by a few Wh
            # (e.g. 22.901 -> 22.899 kWh); keep them monotonic. A real reset
            # at midnight drops far below this band.
            new_value = old_value
        self._attr_native_value = new_value
