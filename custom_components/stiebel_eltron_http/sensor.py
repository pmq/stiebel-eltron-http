"""Sensor platform for Stiebel Eltron ISG without Modbus."""

from __future__ import annotations

from typing import TYPE_CHECKING

from homeassistant.components.binary_sensor import (
    BinarySensorDeviceClass,
    BinarySensorEntity,
    BinarySensorEntityDescription,
)
from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorEntityDescription,
    SensorStateClass,
)
from homeassistant.const import PERCENTAGE, UnitOfEnergy, UnitOfTemperature
from homeassistant.core import callback
from homeassistant.helpers import entity_registry as er

from custom_components.stiebel_eltron_http.const import LOGGER

from .const import (
    AUXILIARY_HEATER_STATUS_KEY,
    BOOSTER_HEATER_1_STATUS_KEY,
    BOOSTER_HEATER_2_STATUS_KEY,
    COMPRESSOR_STARTS_KEY,
    COMPRESSOR_STATUS_KEY,
    DEFROST_STATUS_KEY,
    DHW_TEMPERATURE_KEY,
    FLOW_TEMPERATURE_KEY,
    HEATING_KEY,
    OUTSIDE_TEMPERATURE_KEY,
    POWER_CONSUMPTION_DHW_KEY,
    POWER_CONSUMPTION_KEY,
    ROOM_HUMIDITY_KEY,
    ROOM_TEMPERATURE_KEY,
    TARGET_DHW_TEMPERATURE_KEY,
    TARGET_FLOW_TEMPERATURE_KEY,
    TOTAL_HEATING_KEY,
    TOTAL_POWER_CONSUMPTION_DHW_KEY,
    TOTAL_POWER_CONSUMPTION_KEY,
)
from .entity import StiebelEltronHttpEntity
from .process_data import PROCESS_VALUE_DESCRIPTIONS

if TYPE_CHECKING:
    from homeassistant.core import HomeAssistant
    from homeassistant.helpers.entity_platform import AddEntitiesCallback

    from .coordinator import StiebelEltronHttpDataUpdateCoordinator
    from .data import StiebelEltronHttpConfigEntry


SENSOR_ENTITY_DESCRIPTIONS = (
    SensorEntityDescription(
        key=ROOM_TEMPERATURE_KEY,
        translation_key=ROOM_TEMPERATURE_KEY,
        icon="mdi:thermometer",
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        device_class=SensorDeviceClass.TEMPERATURE,
        state_class=SensorStateClass.MEASUREMENT,
    ),
    SensorEntityDescription(
        key=ROOM_HUMIDITY_KEY,
        translation_key=ROOM_HUMIDITY_KEY,
        icon="mdi:water-percent",
        native_unit_of_measurement=PERCENTAGE,
        device_class=SensorDeviceClass.HUMIDITY,
        state_class=SensorStateClass.MEASUREMENT,
    ),
    SensorEntityDescription(
        key=OUTSIDE_TEMPERATURE_KEY,
        translation_key=OUTSIDE_TEMPERATURE_KEY,
        icon="mdi:thermometer",
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        device_class=SensorDeviceClass.TEMPERATURE,
        state_class=SensorStateClass.MEASUREMENT,
    ),
    SensorEntityDescription(
        key=DHW_TEMPERATURE_KEY,
        translation_key=DHW_TEMPERATURE_KEY,
        icon="mdi:water-thermometer",
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        device_class=SensorDeviceClass.TEMPERATURE,
        state_class=SensorStateClass.MEASUREMENT,
    ),
    SensorEntityDescription(
        key=TARGET_DHW_TEMPERATURE_KEY,
        translation_key=TARGET_DHW_TEMPERATURE_KEY,
        icon="mdi:water-thermometer",
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        device_class=SensorDeviceClass.TEMPERATURE,
        state_class=SensorStateClass.MEASUREMENT,
    ),
    SensorEntityDescription(
        key=HEATING_KEY,
        translation_key=HEATING_KEY,
        icon="mdi:radiator",
        native_unit_of_measurement=UnitOfEnergy.KILO_WATT_HOUR,
        device_class=SensorDeviceClass.ENERGY,
        state_class=SensorStateClass.TOTAL_INCREASING,
    ),
    SensorEntityDescription(
        key=TOTAL_HEATING_KEY,
        translation_key=TOTAL_HEATING_KEY,
        icon="mdi:radiator",
        native_unit_of_measurement=UnitOfEnergy.KILO_WATT_HOUR,
        device_class=SensorDeviceClass.ENERGY,
        state_class=SensorStateClass.TOTAL,
    ),
    SensorEntityDescription(
        key=POWER_CONSUMPTION_KEY,
        translation_key=POWER_CONSUMPTION_KEY,
        icon="mdi:lightning-bolt",
        native_unit_of_measurement=UnitOfEnergy.KILO_WATT_HOUR,
        device_class=SensorDeviceClass.ENERGY,
        state_class=SensorStateClass.TOTAL_INCREASING,
    ),
    SensorEntityDescription(
        key=POWER_CONSUMPTION_DHW_KEY,
        translation_key=POWER_CONSUMPTION_DHW_KEY,
        icon="mdi:lightning-bolt",
        native_unit_of_measurement=UnitOfEnergy.KILO_WATT_HOUR,
        device_class=SensorDeviceClass.ENERGY,
        state_class=SensorStateClass.TOTAL_INCREASING,
    ),
    SensorEntityDescription(
        key=TOTAL_POWER_CONSUMPTION_KEY,
        translation_key=TOTAL_POWER_CONSUMPTION_KEY,
        icon="mdi:lightning-bolt",
        native_unit_of_measurement=UnitOfEnergy.KILO_WATT_HOUR,
        device_class=SensorDeviceClass.ENERGY,
        state_class=SensorStateClass.TOTAL,
    ),
    SensorEntityDescription(
        key=TOTAL_POWER_CONSUMPTION_DHW_KEY,
        translation_key=TOTAL_POWER_CONSUMPTION_DHW_KEY,
        icon="mdi:lightning-bolt",
        native_unit_of_measurement=UnitOfEnergy.KILO_WATT_HOUR,
        device_class=SensorDeviceClass.ENERGY,
        state_class=SensorStateClass.TOTAL,
    ),
    SensorEntityDescription(
        key=FLOW_TEMPERATURE_KEY,
        translation_key=FLOW_TEMPERATURE_KEY,
        icon="mdi:water-thermometer",
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        device_class=SensorDeviceClass.TEMPERATURE,
        state_class=SensorStateClass.MEASUREMENT,
    ),
    SensorEntityDescription(
        key=TARGET_FLOW_TEMPERATURE_KEY,
        translation_key=TARGET_FLOW_TEMPERATURE_KEY,
        icon="mdi:water-thermometer",
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        device_class=SensorDeviceClass.TEMPERATURE,
        state_class=SensorStateClass.MEASUREMENT,
    ),
    SensorEntityDescription(
        key=COMPRESSOR_STARTS_KEY,
        translation_key=COMPRESSOR_STARTS_KEY,
        icon="mdi:heat-pump",
        native_unit_of_measurement=None,
        device_class=None,
        state_class=SensorStateClass.TOTAL,
    ),
)

BINARY_SENSOR_ENTITY_DESCRIPTIONS = (
    BinarySensorEntityDescription(
        key=COMPRESSOR_STATUS_KEY,
        translation_key=COMPRESSOR_STATUS_KEY,
        icon="mdi:heat-pump",
        device_class=BinarySensorDeviceClass.RUNNING,
    ),
    BinarySensorEntityDescription(
        key=AUXILIARY_HEATER_STATUS_KEY,
        translation_key=AUXILIARY_HEATER_STATUS_KEY,
        icon="mdi:heating-coil",
        device_class=BinarySensorDeviceClass.RUNNING,
    ),
    BinarySensorEntityDescription(
        key=BOOSTER_HEATER_1_STATUS_KEY,
        translation_key=BOOSTER_HEATER_1_STATUS_KEY,
        icon="mdi:heat-wave",
        device_class=BinarySensorDeviceClass.RUNNING,
    ),
    BinarySensorEntityDescription(
        key=BOOSTER_HEATER_2_STATUS_KEY,
        translation_key=BOOSTER_HEATER_2_STATUS_KEY,
        icon="mdi:heat-wave",
        device_class=BinarySensorDeviceClass.RUNNING,
    ),
    BinarySensorEntityDescription(
        key=DEFROST_STATUS_KEY,
        translation_key=DEFROST_STATUS_KEY,
        icon="mdi:snowflake-melt",
        device_class=BinarySensorDeviceClass.RUNNING,
    ),
)


# All entities are updated by one coordinator, the platform itself does no I/O
PARALLEL_UPDATES = 0


async def async_setup_entry(
    hass: HomeAssistant,
    entry: StiebelEltronHttpConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up the sensor platform."""
    # What an ISG shows depends on model, controller and operating state
    # (e.g. no room sensor, no heat source pump). Create an entity once its
    # value has been seen (now, in an earlier run, or later on); while the ISG
    # does not show the row, the entity reports "unknown".
    coordinator = entry.runtime_data.coordinator
    registry = er.async_get(hass)
    known_unique_ids = {
        entity.unique_id
        for entity in er.async_entries_for_config_entry(registry, entry.entry_id)
    }
    added_keys: set[str] = set()
    candidates = [
        *((d, StiebelEltronHttpSensor) for d in SENSOR_ENTITY_DESCRIPTIONS),
        *(
            (d, StiebelEltronHttpBinarySensor)
            for d in BINARY_SENSOR_ENTITY_DESCRIPTIONS
        ),
        *((d, StiebelEltronHttpSensor) for d in PROCESS_VALUE_DESCRIPTIONS),
    ]

    @callback
    def _async_add_seen_entities() -> None:
        data = coordinator.data or {}
        new_entities = []
        for description, entity_class in candidates:
            if description.key in added_keys:
                continue
            unique_id = f"{entry.entry_id}_{description.key}"
            if data.get(description.key) is not None or unique_id in known_unique_ids:
                added_keys.add(description.key)
                new_entities.append(
                    entity_class(
                        coordinator=coordinator, entity_description=description
                    )
                )
        if new_entities:
            async_add_entities(new_entities)

    _async_add_seen_entities()
    entry.async_on_unload(coordinator.async_add_listener(_async_add_seen_entities))


class StiebelEltronHttpSensor(StiebelEltronHttpEntity, SensorEntity):
    """Stiebel Eltron HTTP Sensor class."""

    def __init__(
        self,
        coordinator: StiebelEltronHttpDataUpdateCoordinator,
        entity_description: SensorEntityDescription,
    ) -> None:
        """Initialize the sensor class."""
        super().__init__(coordinator, entity_description)
        self._attr_native_value = (coordinator.data or {}).get(entity_description.key)

    def _handle_coordinator_update(self) -> None:
        """Handle updated data from the coordinator."""
        LOGGER.debug("Coordinator update received: %s", self.coordinator.data)

        new_value = self.coordinator.data.get(self.entity_description.key)
        LOGGER.debug(
            "Sensor %s updated with new value: %s",
            self.entity_description.key,
            new_value,
        )
        # update the sensor state based on the coordinator data
        self._attr_native_value = new_value

        return super()._handle_coordinator_update()


class StiebelEltronHttpBinarySensor(StiebelEltronHttpEntity, BinarySensorEntity):
    """Stiebel Eltron HTTP Binary Sensor class."""

    def __init__(
        self,
        coordinator: StiebelEltronHttpDataUpdateCoordinator,
        entity_description: BinarySensorEntityDescription,
    ) -> None:
        """Initialize the binary sensor class."""
        super().__init__(coordinator, entity_description)
        self._attr_is_on = (coordinator.data or {}).get(entity_description.key)

    def _handle_coordinator_update(self) -> None:
        """Handle updated data from the coordinator."""
        LOGGER.debug("Coordinator update received: %s", self.coordinator.data)

        new_value = self.coordinator.data.get(self.entity_description.key)
        LOGGER.debug(
            "Binary sensor %s updated with new value: %s",
            self.entity_description.key,
            new_value,
        )
        # update the sensor state based on the coordinator data
        self._attr_is_on = new_value

        return super()._handle_coordinator_update()
