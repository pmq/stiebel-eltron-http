"""Tests for sensor state handling."""

# ruff: noqa: D102, PT009, SLF001

from types import SimpleNamespace
from unittest import TestCase

from homeassistant.components.sensor import SensorStateClass

from custom_components.stiebel_eltron_http.const import (
    COMPRESSOR_STARTS_KEY,
    POWER_CONSUMPTION_KEY,
)
from custom_components.stiebel_eltron_http.isg_values import SENSOR_DESCRIPTIONS
from custom_components.stiebel_eltron_http.sensor import StiebelEltronHttpSensor

DESCRIPTIONS_BY_KEY = {
    description.key: description for description in SENSOR_DESCRIPTIONS
}


def _updated_value(key: str, old_value: float, new_value: float) -> float:
    sensor = SimpleNamespace(
        entity_description=DESCRIPTIONS_BY_KEY[key],
        native_value_from_coordinator=new_value,
        _attr_native_value=old_value,
    )
    StiebelEltronHttpSensor._update_from_coordinator(sensor)
    return sensor._attr_native_value


class CounterJitterTests(TestCase):
    """Small energy counter recalculation dips are ignored."""

    def test_small_energy_dip_is_suppressed(self) -> None:
        self.assertEqual(_updated_value(POWER_CONSUMPTION_KEY, 22.901, 22.899), 22.901)

    def test_large_energy_counter_drop_is_not_suppressed(self) -> None:
        description = DESCRIPTIONS_BY_KEY["total_dhw_heating_energy"]
        self.assertTrue(description.energy)
        self.assertEqual(description.state_class, SensorStateClass.TOTAL_INCREASING)
        self.assertEqual(
            _updated_value("total_dhw_heating_energy", 40_000.0, 36_000.0),
            36_000.0,
        )

    def test_non_energy_counter_drop_is_not_suppressed(self) -> None:
        self.assertEqual(
            _updated_value(COMPRESSOR_STARTS_KEY, 40_000.0, 36_000.0), 36_000.0
        )
