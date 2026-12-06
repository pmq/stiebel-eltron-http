"""
Generic parsing of ISG info/diagnosis pages.

The ISG renders every value page as one or more ``<table class="info">``
blocks: a ``<th>`` heading followed by ``key``/``value`` rows. Which rows are
present depends on the heat pump model, the controller generation (WPM 3i,
WPM4/WPMsystem, LWZ, ...) and on the current operating state: rows of
components that are switched off or not detected may simply be missing, and
status pages only list the items that are currently "on".

This module therefore never assumes a row exists. It parses whatever is on
the page into a nested ``{table heading: {row label: raw value}}`` mapping
and resolves the catalog below against it. Missing rows yield no value.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field

import bs4
from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntityDescription,
    SensorStateClass,
)
from homeassistant.const import (
    PERCENTAGE,
    UnitOfElectricCurrent,
    UnitOfElectricPotential,
    UnitOfEnergy,
    UnitOfFrequency,
    UnitOfPower,
    UnitOfPressure,
    UnitOfTemperature,
    UnitOfTime,
    UnitOfVolumeFlowRate,
)

from .const import (
    DIAGNOSIS_ANALYSIS_PATH,
    DIAGNOSIS_HEAT_PUMP_STATUS_PATH,
    DIAGNOSIS_SYSTEM_STATUS_PATH,
    ICON_ON_SRC,
    INFO_HEATPUMP_PATH,
    INFO_SYSTEM_PATH,
)

# Logical page names, resolved to "?s=x,y" paths per device
PAGE_INFO_SYSTEM = "info_system"
PAGE_INFO_HEATPUMP = "info_heatpump"
PAGE_DIAGNOSIS_SYSTEM_STATUS = "diagnosis_system_status"
PAGE_DIAGNOSIS_HEAT_PUMP_STATUS = "diagnosis_heat_pump_status"
PAGE_DIAGNOSIS_ANALYSIS = "diagnosis_analysis"

DEFAULT_PAGES: dict[str, str] = {
    PAGE_INFO_SYSTEM: INFO_SYSTEM_PATH,
    PAGE_INFO_HEATPUMP: INFO_HEATPUMP_PATH,
    PAGE_DIAGNOSIS_SYSTEM_STATUS: DIAGNOSIS_SYSTEM_STATUS_PATH,
    PAGE_DIAGNOSIS_HEAT_PUMP_STATUS: DIAGNOSIS_HEAT_PUMP_STATUS_PATH,
    PAGE_DIAGNOSIS_ANALYSIS: DIAGNOSIS_ANALYSIS_PATH,
}

_PATH_RE = re.compile(r"^/?(\?s=\d+(?:,\d+)?)$")
_NUMBER_RE = re.compile(r"^\s*(-?\d+(?:[.,]\d+)?)\s*(.*?)\s*$")

PageTables = dict[str, dict[str, str | bool]]


def _normalize_path(href: str) -> str | None:
    match = _PATH_RE.match(href.strip())
    return "/" + match.group(1) if match else None


def discover_pages(page_content: str) -> dict[str, str]:
    """
    Resolve logical page names to ``?s=`` paths using the navigation menu.

    The menu ids differ between controller generations (e.g. INFO > HEAT PUMP
    is ``?s=1,1`` on WPM4 but ``?s=1,2`` on WPM 3i), so they are read from
    the menu instead of being hard-coded. The lookup is language independent:

    * the first two entries of menu group 1 (INFO) are SYSTEM and HEAT PUMP,
    * diagnosis pages are only used if their default id exists in the menu,
      the analysis page is located by its label containing "ANALY".

    Pages that cannot be found are left out; callers fall back to
    :data:`DEFAULT_PAGES` only when the menu could not be read at all.
    """
    soup = bs4.BeautifulSoup(page_content, "html.parser")
    links: list[tuple[str, str]] = []
    for anchor in soup.find_all("a", href=True):
        path = _normalize_path(str(anchor["href"]))
        if path and all(path != known for _, known in links):
            links.append((anchor.get_text(strip=True).upper(), path))

    if not links:
        return dict(DEFAULT_PAGES)

    pages: dict[str, str] = {}
    info_paths = [path for _, path in links if path.startswith("/?s=1,")]
    if info_paths:
        pages[PAGE_INFO_SYSTEM] = info_paths[0]
    if len(info_paths) > 1:
        pages[PAGE_INFO_HEATPUMP] = info_paths[1]

    known_paths = {path for _, path in links}
    for page in (PAGE_DIAGNOSIS_SYSTEM_STATUS, PAGE_DIAGNOSIS_HEAT_PUMP_STATUS):
        if DEFAULT_PAGES[page] in known_paths:
            pages[page] = DEFAULT_PAGES[page]

    for label, path in links:
        if path.startswith("/?s=2,") and "ANALY" in label:
            pages[PAGE_DIAGNOSIS_ANALYSIS] = path
            break

    return pages


def parse_tables(page_content: str) -> PageTables:
    """
    Parse all ``info`` tables of a page into ``{heading: {label: value}}``.

    Values are the raw strings as shown (e.g. ``"21,6°C"``); status icons
    become ``True`` (on) / ``False`` (other icon). Tables without heading or
    rows, rows without value cells and nested layout tables are tolerated.
    """
    soup = bs4.BeautifulSoup(page_content, "html.parser")
    result: PageTables = {}

    for table in soup.find_all("table"):
        heading_cell = table.find("th")
        heading = heading_cell.get_text(strip=True).upper() if heading_cell else ""
        rows = result.setdefault(heading, {})

        for row in table.find_all("tr"):
            if row.find_parent("table") is not table:
                continue  # belongs to a nested table
            cells = row.find_all("td", recursive=False)
            if len(cells) < 2:  # noqa: PLR2004
                continue
            label = cells[0].get_text(" ", strip=True).upper()
            if not label:
                continue
            icon = cells[1].find("img")
            if icon is not None and icon.get("src"):
                rows[label] = ICON_ON_SRC in str(icon["src"])
            else:
                rows[label] = cells[1].get_text(strip=True)

    return {heading: rows for heading, rows in result.items() if rows}


def parse_number(raw: str | bool | None) -> tuple[float | None, str]:  # noqa: FBT001
    """Split an ISG value like ``"-12,3°C"`` into ``(-12.3, "°C")``."""
    if not isinstance(raw, str):
        return None, ""
    match = _NUMBER_RE.match(raw)
    if not match:
        return None, ""
    return float(match.group(1).replace(",", ".")), match.group(2)


_ENERGY_FACTORS_TO_KWH = {"WH": 0.001, "KWH": 1.0, "MWH": 1000.0}


def _to_kwh(value: float, unit: str) -> float | None:
    factor = _ENERGY_FACTORS_TO_KWH.get(unit.upper())
    return None if factor is None else round(value * factor, 3)


@dataclass(frozen=True, kw_only=True)
class IsgValueDescription(SensorEntityDescription):
    """A value shown on an ISG page, located by page, table and row label."""

    pages: tuple[str, ...]
    # accepted row labels (all UI languages); matched case-insensitively
    labels: tuple[str, ...]
    # restrict the lookup to tables with one of these headings (empty = any)
    tables: tuple[str, ...] = field(default=())
    # convert energy values (Wh/kWh/MWh) to kWh
    energy: bool = False

    def extract(self, data: dict[str, PageTables]) -> float | None:
        """Return the value, or None if the row is not shown right now."""
        for page in self.pages:
            for heading, rows in data.get(page, {}).items():
                if self.tables and heading not in self.tables:
                    continue
                for label in self.labels:
                    if label in rows:
                        value, unit = parse_number(rows[label])
                        if value is None:
                            return None
                        return _to_kwh(value, unit) if self.energy else value
        return None


_INFO = (PAGE_INFO_HEATPUMP,)
_SYS = (PAGE_INFO_SYSTEM,)
_ANA = (PAGE_DIAGNOSIS_ANALYSIS,)
_PROCESS = ("PROZESSDATEN", "PROCESS DATA")
_RUNTIME = ("LAUFZEIT", "RUNTIME")
_HEAT = ("WÄRMEMENGE", "AMOUNT OF HEAT")
_HEATING = ("HEIZUNG", "HEATING")
_SOURCE = ("QUELLE", "SOURCE")

_C = UnitOfTemperature.CELSIUS
_TEMP = {
    "native_unit_of_measurement": _C,
    "device_class": SensorDeviceClass.TEMPERATURE,
    "state_class": SensorStateClass.MEASUREMENT,
    "suggested_display_precision": 1,
}
_PRESSURE = {
    "native_unit_of_measurement": UnitOfPressure.BAR,
    "device_class": SensorDeviceClass.PRESSURE,
    "state_class": SensorStateClass.MEASUREMENT,
    "suggested_display_precision": 2,
}
_FREQ = {
    "native_unit_of_measurement": UnitOfFrequency.HERTZ,
    "device_class": SensorDeviceClass.FREQUENCY,
    "state_class": SensorStateClass.MEASUREMENT,
    "icon": "mdi:sine-wave",
}
_PCT = {
    "native_unit_of_measurement": PERCENTAGE,
    "state_class": SensorStateClass.MEASUREMENT,
}
_FLOW = {
    "native_unit_of_measurement": UnitOfVolumeFlowRate.LITERS_PER_MINUTE,
    "device_class": SensorDeviceClass.VOLUME_FLOW_RATE,
    "state_class": SensorStateClass.MEASUREMENT,
}
_HOURS = {
    "native_unit_of_measurement": UnitOfTime.HOURS,
    "device_class": SensorDeviceClass.DURATION,
    "state_class": SensorStateClass.TOTAL_INCREASING,
    "icon": "mdi:timer-outline",
}
_ENERGY_TOTAL = {
    "native_unit_of_measurement": UnitOfEnergy.KILO_WATT_HOUR,
    "device_class": SensorDeviceClass.ENERGY,
    "state_class": SensorStateClass.TOTAL_INCREASING,
    "energy": True,
}
_KELVIN_DIFF = {
    "native_unit_of_measurement": "K",
    "state_class": SensorStateClass.MEASUREMENT,
    "icon": "mdi:thermometer-lines",
}


def _d(key: str, name: str, pages: tuple[str, ...], labels: tuple[str, ...],
       **kwargs: object) -> IsgValueDescription:  # fmt: skip
    return IsgValueDescription(key=key, name=name, pages=pages, labels=labels,
                               **kwargs)  # type: ignore[arg-type]  # fmt: skip


# Labels verified on German ISG UIs (WPM4 v12.2.3 and WPM 3i). English labels
# are best guesses and need confirmation with fixtures from English ISGs.
PROCESS_VALUE_DESCRIPTIONS: tuple[IsgValueDescription, ...] = (
    # --- INFO > HEAT PUMP > PROCESS DATA -----------------------------------
    _d(
        "compressor_speed_actual",
        "Compressor speed actual",
        _INFO,
        ("ISTDREHZAHL VERDICHTER", "ACTUAL COMPRESSOR SPEED"),
        **_FREQ,
    ),
    _d(
        "compressor_speed_target",
        "Compressor speed target",
        _INFO,
        ("SOLLDREHZAHL VERDICHTER", "SET COMPRESSOR SPEED"),
        **_FREQ,
    ),
    _d(
        "source_flow_temperature",
        "Heat source flow temperature",
        _INFO,
        ("VORLAUFTEMPERATUR WÄRMEQUELLE", "SOURCE FLOW TEMPERATURE"),
        **_TEMP,
    ),
    _d(
        "source_return_temperature",
        "Heat source return temperature",
        _INFO,
        ("RÜCKLAUFTEMPERATUR WÄRMEQUELLE", "SOURCE RETURN TEMPERATURE"),
        **_TEMP,
    ),
    _d(
        "source_pump_power",
        "Heat source pump power",
        _INFO,
        ("LEISTUNG WÄRMEQUELLENPUMPE", "SOURCE PUMP OUTPUT"),
        icon="mdi:pump",
        **_PCT,
    ),
    _d(
        "source_pressure",
        "Heat source pressure",
        (*_INFO, *_SYS),
        ("WÄRMEQUELLENDRUCK", "QUELLENDRUCK", "SOURCE PRESSURE"),
        **_PRESSURE,
    ),
    _d(
        "source_temperature",
        "Heat source temperature",
        _SYS,
        ("QUELLENTEMPERATUR", "SOURCE TEMPERATURE"),
        tables=_SOURCE,
        **_TEMP,
    ),
    _d(
        "hp_flow_temperature",
        "Heat pump flow temperature",
        _INFO,
        ("VORLAUFTEMPERATUR", "FLOW TEMPERATURE"),
        tables=_PROCESS,
        **_TEMP,
    ),
    _d(
        "hp_return_temperature",
        "Heat pump return temperature",
        _INFO,
        ("RÜCKLAUFTEMPERATUR", "RETURN TEMPERATURE"),
        tables=_PROCESS,
        **_TEMP,
    ),
    _d(
        "evaporator_temperature",
        "Evaporator temperature",
        _INFO,
        ("VERDAMPFERTEMPERATUR", "EVAPORATOR TEMPERATURE"),
        **_TEMP,
    ),
    _d(
        "evaporator_exhaust_air_temperature",
        "Evaporator exhaust air temperature",
        _INFO,
        ("VERDAMPFER FORTLUFTTEMPERATUR",),
        **_TEMP,
    ),
    _d(
        "compressor_inlet_temperature",
        "Compressor inlet temperature",
        _INFO,
        ("VERDICHTEREINTRITTSTEMPERATUR", "COMPRESSOR INLET TEMPERATURE"),
        **_TEMP,
    ),
    _d(
        "intermediate_injection_temperature",
        "Intermediate injection temperature",
        _INFO,
        ("ZWISCHENEINSPRITZUNGSTEMP",),
        entity_registry_enabled_default=False,
        **_TEMP,
    ),
    _d(
        "hot_gas_temperature",
        "Hot gas temperature",
        _INFO,
        ("HEISSGASTEMPERATUR", "HOT GAS TEMPERATURE"),
        **_TEMP,
    ),
    _d(
        "condenser_temperature",
        "Condenser temperature",
        _INFO,
        ("VERFLÜSSIGERTEMPERATUR", "CONDENSER TEMPERATURE"),
        **_TEMP,
    ),
    _d(
        "oil_sump_temperature",
        "Oil sump temperature",
        _INFO,
        ("ÖLSUMPFTEMPERATUR", "OIL SUMP TEMPERATURE"),
        **_TEMP,
    ),
    _d(
        "low_pressure",
        "Low pressure",
        _INFO,
        ("DRUCK NIEDERDRUCK", "LOW PRESSURE"),
        **_PRESSURE,
    ),
    _d(
        "medium_pressure",
        "Medium pressure",
        _INFO,
        ("DRUCK MITTELDRUCK", "MEDIUM PRESSURE"),
        **_PRESSURE,
    ),
    _d(
        "high_pressure",
        "High pressure",
        _INFO,
        ("DRUCK HOCHDRUCK", "HIGH PRESSURE"),
        **_PRESSURE,
    ),
    _d(
        "hp_volume_flow",
        "Heat pump water flow",
        _INFO,
        ("WP WASSERVOLUMENSTROM", "HP WATER FLOW RATE"),
        **_FLOW,
    ),
    _d(
        "inverter_current",
        "Inverter current",
        _INFO,
        ("STROM INVERTER", "INVERTER CURRENT"),
        native_unit_of_measurement=UnitOfElectricCurrent.AMPERE,
        device_class=SensorDeviceClass.CURRENT,
        state_class=SensorStateClass.MEASUREMENT,
    ),
    _d(
        "inverter_voltage",
        "Inverter voltage",
        _INFO,
        ("SPANNUNG INVERTER", "INVERTER VOLTAGE"),
        native_unit_of_measurement=UnitOfElectricPotential.VOLT,
        device_class=SensorDeviceClass.VOLTAGE,
        state_class=SensorStateClass.MEASUREMENT,
    ),
    _d(
        "inverter_power",
        "Inverter power input",
        _INFO,
        ("INVERTER AUFNAHMELEISTUNG", "INVERTER POWER INPUT"),
        native_unit_of_measurement=UnitOfPower.KILO_WATT,
        device_class=SensorDeviceClass.POWER,
        state_class=SensorStateClass.MEASUREMENT,
    ),
    _d(
        "fan_power",
        "Fan power",
        _INFO,
        ("LÜFTERLEISTUNG RELATIV", "FAN POWER REL"),
        icon="mdi:fan",
        **_PCT,
    ),
    # --- INFO > HEAT PUMP > AMOUNT OF HEAT / RUNTIME / STARTS --------------
    _d(
        "dhw_heating_energy",
        "DHW heat produced today",
        _INFO,
        ("VD WARMWASSER TAG", "VD DHW DAY"),
        tables=_HEAT,
        native_unit_of_measurement=UnitOfEnergy.KILO_WATT_HOUR,
        device_class=SensorDeviceClass.ENERGY,
        state_class=SensorStateClass.TOTAL_INCREASING,
        energy=True,
    ),
    _d(
        "total_dhw_heating_energy",
        "DHW heat produced total",
        _INFO,
        ("VD WARMWASSER SUMME", "VD DHW TOTAL"),
        tables=_HEAT,
        **_ENERGY_TOTAL,
    ),
    _d(
        "total_booster_heating_energy",
        "Booster heater heat total",
        _INFO,
        ("NHZ HEIZEN SUMME", "BH HEATING TOTAL"),
        tables=_HEAT,
        **_ENERGY_TOTAL,
    ),
    _d(
        "total_booster_dhw_energy",
        "Booster heater DHW heat total",
        _INFO,
        ("NHZ WARMWASSER SUMME", "BH DHW TOTAL"),
        tables=_HEAT,
        **_ENERGY_TOTAL,
    ),
    _d(
        "runtime_heating",
        "Compressor runtime heating",
        _INFO,
        ("VD HEIZEN", "VD HEATING"),
        tables=_RUNTIME,
        **_HOURS,
    ),
    _d(
        "runtime_dhw",
        "Compressor runtime DHW",
        _INFO,
        ("VD WARMWASSER", "VD DHW"),
        tables=_RUNTIME,
        **_HOURS,
    ),
    _d(
        "runtime_defrost",
        "Compressor runtime defrost",
        _INFO,
        ("VD ABTAUEN", "VD DEFROST"),
        tables=_RUNTIME,
        **_HOURS,
    ),
    _d(
        "runtime_booster_1",
        "Booster heater 1 runtime",
        _INFO,
        ("NHZ 1", "BH 1"),
        tables=_RUNTIME,
        **_HOURS,
    ),
    _d(
        "runtime_booster_2",
        "Booster heater 2 runtime",
        _INFO,
        ("NHZ 2", "BH 2"),
        tables=_RUNTIME,
        **_HOURS,
    ),
    _d(
        "runtime_booster_1_2",
        "Booster heater 1/2 runtime",
        _INFO,
        ("NHZ 1/2", "BH 1/2"),
        tables=_RUNTIME,
        **_HOURS,
    ),
    _d(
        "runtime_passive_cooling",
        "Passive cooling runtime",
        _INFO,
        ("PASSIVKÜHLUNG", "PASSIVE COOLING"),
        tables=_RUNTIME,
        **_HOURS,
    ),
    _d(
        "defrost_starts",
        "Defrost starts",
        _INFO,
        ("STARTS ABTAUEN", "DEFROST STARTS"),
        tables=_RUNTIME,
        state_class=SensorStateClass.TOTAL_INCREASING,
        icon="mdi:snowflake-melt",
    ),
    # --- INFO > SYSTEM ------------------------------------------------------
    _d(
        "hp_flow_temperature_actual",
        "Flow temperature heat pump",
        _SYS,
        ("VORLAUFISTTEMPERATUR WP", "ACTUAL FLOW TEMPERATURE HP"),
        **_TEMP,
    ),
    _d(
        "booster_flow_temperature_actual",
        "Flow temperature booster heater",
        _SYS,
        ("VORLAUFISTTEMPERATUR NHZ", "ACTUAL FLOW TEMPERATURE NHZ"),
        **_TEMP,
    ),
    _d(
        "return_temperature_actual",
        "Return temperature",
        _SYS,
        (
            "RÜCKLAUFISTTEMPERATUR WP",
            "RÜCKLAUFISTTEMPERATUR",
            "ACTUAL RETURN TEMPERATURE",
        ),
        **_TEMP,
    ),
    _d(
        "buffer_temperature",
        "Buffer temperature",
        _SYS,
        ("PUFFERISTTEMPERATUR", "ACTUAL BUFFER TEMPERATURE"),
        **_TEMP,
    ),
    _d(
        "target_buffer_temperature",
        "Buffer target temperature",
        _SYS,
        ("PUFFERSOLLTEMPERATUR", "SET BUFFER TEMPERATURE"),
        **_TEMP,
    ),
    _d(
        "heating_pressure",
        "Heating circuit pressure",
        _SYS,
        ("HEIZUNGSDRUCK", "HEATING PRESSURE"),
        **_PRESSURE,
    ),
    _d(
        "heating_volume_flow",
        "Heating circuit flow",
        _SYS,
        ("VOLUMENSTROM", "FLOW RATE"),
        tables=_HEATING,
        **_FLOW,
    ),
    _d(
        "target_room_temperature",
        "Room target temperature",
        _SYS,
        ("SOLLTEMPERATUR 1", "SET TEMPERATURE 1"),
        **_TEMP,
    ),
    _d(
        "dew_point_temperature",
        "Dew point temperature",
        _SYS,
        ("TAUPUNKTTEMPERATUR 1", "DEW POINT TEMPERATURE 1"),
        entity_registry_enabled_default=False,
        **_TEMP,
    ),
    # --- DIAGNOSIS > HEAT PUMP STATUS / SYSTEM STATUS -----------------------
    _d(
        "remaining_standstill",
        "Remaining compressor standstill",
        (PAGE_DIAGNOSIS_HEAT_PUMP_STATUS, PAGE_DIAGNOSIS_SYSTEM_STATUS),
        ("RESTSTILLSTANDSZEIT", "RESTSTILLSTAND", "REMAINING IDLE TIME"),
        native_unit_of_measurement=UnitOfTime.MINUTES,
        device_class=SensorDeviceClass.DURATION,
        state_class=SensorStateClass.MEASUREMENT,
        icon="mdi:timer-sand",
    ),
    # --- DIAGNOSIS > HEAT PUMP ANALYSIS (expert values, disabled) -----------
    _d(
        "superheat_target",
        "Suction gas superheat target",
        _ANA,
        ("SOLL-ÜBERHITZUNG SAUGGAS VERDICHTER",),
        entity_registry_enabled_default=False,
        **_KELVIN_DIFF,
    ),
    _d(
        "superheat_actual",
        "Suction gas superheat actual",
        _ANA,
        ("IST-ÜBERHITZUNG SAUGGAS VERDICHTER",),
        entity_registry_enabled_default=False,
        **_KELVIN_DIFF,
    ),
    _d(
        "exv_opening",
        "Expansion valve opening",
        _ANA,
        ("ÖFFUNGSGRAD EXV",),
        entity_registry_enabled_default=False,
        icon="mdi:valve",
        **_PCT,
    ),
    _d(
        "subcooling_condenser",
        "Condenser subcooling",
        _ANA,
        ("UNTERK COND",),
        entity_registry_enabled_default=False,
        **_TEMP,
    ),
    _d(
        "inverter_ambient_temperature",
        "Inverter ambient temperature",
        _ANA,
        ("UMGEBUNGSTEMPERATUR INVERTER",),
        entity_registry_enabled_default=False,
        **_TEMP,
    ),
    _d(
        "inverter_compressor_temperature",
        "Inverter compressor temperature",
        _ANA,
        ("TEMPERATUR INV-VERDICHTER",),
        entity_registry_enabled_default=False,
        **_TEMP,
    ),
    _d(
        "compressor_motor_current",
        "Compressor motor current",
        _ANA,
        ("STROM MOTOR",),
        entity_registry_enabled_default=False,
        native_unit_of_measurement=UnitOfElectricCurrent.AMPERE,
        device_class=SensorDeviceClass.CURRENT,
        state_class=SensorStateClass.MEASUREMENT,
    ),
    _d(
        "compressor_speed_limit",
        "Compressor speed limit",
        _ANA,
        ("VERDICHTERDREHZAHLGRENZE",),
        entity_registry_enabled_default=False,
        state_class=SensorStateClass.MEASUREMENT,
    ),
)


def extract_process_values(data: dict[str, PageTables]) -> dict[str, float]:
    """
    Resolve the catalog against the parsed pages.

    Only values currently shown by the ISG are returned; absent rows are
    simply not part of the result (the entity then reports "unknown").
    """
    result: dict[str, float] = {}
    for description in PROCESS_VALUE_DESCRIPTIONS:
        value = description.extract(data)
        if value is not None:
            result[description.key] = value
    return result
