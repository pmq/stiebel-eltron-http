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
from dataclasses import dataclass
from typing import Any

import bs4
from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntityDescription,
    SensorStateClass,
)
from homeassistant.const import (
    PERCENTAGE,
    EntityCategory,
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
    LANGUAGE_DIV_CLASS,
)
from .isg_labels import ROW_LABELS, TABLE_LABELS, candidates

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


HTML_LANG_TO_LANGUAGE = {
    "de": "DEUTSCH",
    "en": "ENGLISH",
    "fr": "FRANÇAIS",
    "nl": "NEDERLANDS",
}


def language_from_soup(soup: bs4.BeautifulSoup) -> str | None:
    """
    Return the ISG UI language as shown in its header (e.g. "DEUTSCH").

    Firmware without a language selector (v4.0.0) only sets ``<html lang>``.
    The header wins: ISG connect keeps ``lang="de"`` in every language.
    """
    div = soup.find("div", class_=LANGUAGE_DIV_CLASS)
    text = div.get_text(strip=True).upper() if div else ""
    if text:
        return text
    html = soup.find("html")
    lang_attr = str(html.get("lang", "")) if html else ""
    return HTML_LANG_TO_LANGUAGE.get(lang_attr[:2].lower())


def detect_language(page_content: str) -> str | None:
    """Return the ISG UI language of a page, see :func:`language_from_soup`."""
    return language_from_soup(bs4.BeautifulSoup(page_content, "html.parser"))


@dataclass(frozen=True, kw_only=True)
class IsgValueDescription(SensorEntityDescription):
    """
    A value shown on an ISG page.

    It is located by logical page, optionally a table (key into
    ``isg_labels.TABLE_LABELS``) and its row label (``isg_labels.ROW_LABELS``
    under the description key). The entity name comes from the integration
    translations via ``translation_key``.
    """

    pages: tuple[str, ...]
    table: str | None = None
    # convert energy values (Wh/kWh/MWh) to kWh
    energy: bool = False

    def extract(
        self, data: dict[str, PageTables], language: str | None
    ) -> float | None:
        """Return the value, or None if the row is not shown right now."""
        row_labels = candidates(ROW_LABELS[self.key], language)
        table_labels = (
            candidates(TABLE_LABELS[self.table], language) if self.table else ()
        )
        for page in self.pages:
            for heading, rows in data.get(page, {}).items():
                if table_labels and heading not in table_labels:
                    continue
                for label in row_labels:
                    if label in rows:
                        value, unit = parse_number(rows[label])
                        if value is None:
                            return None
                        return _to_kwh(value, unit) if self.energy else value
        return None


_INFO = (PAGE_INFO_HEATPUMP,)
_SYS = (PAGE_INFO_SYSTEM,)
_ANA = (PAGE_DIAGNOSIS_ANALYSIS,)
_STATUS = (PAGE_DIAGNOSIS_HEAT_PUMP_STATUS, PAGE_DIAGNOSIS_SYSTEM_STATUS)
_DIAG = {"entity_category": EntityCategory.DIAGNOSTIC}
_EXPERT = {
    "entity_category": EntityCategory.DIAGNOSTIC,
    "entity_registry_enabled_default": False,
}

_TEMP = {
    "native_unit_of_measurement": UnitOfTemperature.CELSIUS,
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
}
_ENERGY = {
    "native_unit_of_measurement": UnitOfEnergy.KILO_WATT_HOUR,
    "device_class": SensorDeviceClass.ENERGY,
    "state_class": SensorStateClass.TOTAL_INCREASING,
    "energy": True,
    "table": "amount_of_heat",
}
_KELVIN_DIFF = {
    "native_unit_of_measurement": UnitOfTemperature.KELVIN,
    "state_class": SensorStateClass.MEASUREMENT,
}
_CURRENT = {
    "native_unit_of_measurement": UnitOfElectricCurrent.AMPERE,
    "device_class": SensorDeviceClass.CURRENT,
    "state_class": SensorStateClass.MEASUREMENT,
}


def _d(key: str, pages: tuple[str, ...], **kwargs: Any) -> IsgValueDescription:
    return IsgValueDescription(key=key, translation_key=key, pages=pages, **kwargs)


PROCESS_VALUE_DESCRIPTIONS: tuple[IsgValueDescription, ...] = (
    # --- INFO > HEAT PUMP > PROCESS DATA -----------------------------------
    _d("compressor_speed_actual", _INFO, **_FREQ),
    _d("compressor_speed_target", _INFO, **_FREQ),
    _d("source_flow_temperature", _INFO, **_TEMP),
    _d("source_return_temperature", _INFO, **_TEMP),
    _d("source_pump_power", _INFO, **_PCT),
    _d("source_pressure", (*_INFO, *_SYS), **_PRESSURE),
    _d("source_temperature", _SYS, table="source", **_TEMP),
    _d("hp_flow_temperature", _INFO, table="process_data", **_TEMP),
    _d("hp_return_temperature", _INFO, table="process_data", **_TEMP),
    _d("evaporator_temperature", _INFO, **_TEMP),
    _d("evaporator_exhaust_air_temperature", _INFO, **_TEMP),
    _d("compressor_inlet_temperature", _INFO, **_TEMP),
    _d("intermediate_injection_temperature", _INFO, **_TEMP, **_EXPERT),
    _d("hot_gas_temperature", _INFO, **_TEMP),
    _d("condenser_temperature", _INFO, **_TEMP),
    _d("oil_sump_temperature", _INFO, **_TEMP, **_DIAG),
    _d("low_pressure", _INFO, **_PRESSURE),
    _d("medium_pressure", _INFO, **_PRESSURE),
    _d("high_pressure", _INFO, **_PRESSURE),
    _d("hp_volume_flow", _INFO, **_FLOW),
    _d("inverter_current", _INFO, **_CURRENT, **_DIAG),
    _d(
        "inverter_voltage",
        _INFO,
        native_unit_of_measurement=UnitOfElectricPotential.VOLT,
        device_class=SensorDeviceClass.VOLTAGE,
        state_class=SensorStateClass.MEASUREMENT,
        **_DIAG,
    ),
    _d(
        "inverter_power",
        _INFO,
        native_unit_of_measurement=UnitOfPower.KILO_WATT,
        device_class=SensorDeviceClass.POWER,
        state_class=SensorStateClass.MEASUREMENT,
    ),
    _d("fan_power", _INFO, **_PCT),
    _d("evaporator_inlet_temperature", _INFO, **_TEMP),
    _d("expansion_valve_inlet_temperature", _INFO, **_TEMP, **_DIAG),
    # --- INFO > HEAT PUMP > AMOUNT OF HEAT / RUNTIME ------------------------
    _d("dhw_heating_energy", _INFO, **_ENERGY),
    _d("total_dhw_heating_energy", _INFO, **_ENERGY),
    _d("total_booster_heating_energy", _INFO, **_ENERGY),
    _d("total_booster_dhw_energy", _INFO, **_ENERGY),
    _d("runtime_heating", _INFO, table="runtime", **_HOURS),
    _d("runtime_dhw", _INFO, table="runtime", **_HOURS),
    _d("runtime_defrost", _INFO, table="runtime", **_HOURS),
    _d("runtime_booster_1", _INFO, table="runtime", **_HOURS, **_DIAG),
    _d("runtime_booster_2", _INFO, table="runtime", **_HOURS, **_DIAG),
    _d("runtime_booster_1_2", _INFO, table="runtime", **_HOURS, **_DIAG),
    _d("runtime_passive_cooling", _INFO, table="runtime", **_HOURS),
    _d(
        "defrost_starts",
        _INFO,
        table="runtime",
        state_class=SensorStateClass.TOTAL_INCREASING,
    ),
    _d(
        "defrost_duration",
        _INFO,
        table="runtime",
        native_unit_of_measurement=UnitOfTime.MINUTES,
        device_class=SensorDeviceClass.DURATION,
        state_class=SensorStateClass.MEASUREMENT,
        **_DIAG,
    ),
    # --- INFO > SYSTEM ------------------------------------------------------
    _d("hp_flow_temperature_actual", _SYS, **_TEMP),
    _d("booster_flow_temperature_actual", _SYS, **_TEMP),
    _d("return_temperature_actual", _SYS, **_TEMP),
    _d("buffer_temperature", _SYS, **_TEMP),
    _d("target_buffer_temperature", _SYS, **_TEMP),
    _d("heating_pressure", _SYS, **_PRESSURE),
    _d("heating_volume_flow", _SYS, table="heating", **_FLOW),
    _d("target_room_temperature", _SYS, **_TEMP),
    _d("dew_point_temperature", _SYS, **_TEMP, **_EXPERT),
    # --- DIAGNOSIS ----------------------------------------------------------
    _d(
        "remaining_standstill",
        _STATUS,
        native_unit_of_measurement=UnitOfTime.MINUTES,
        device_class=SensorDeviceClass.DURATION,
        state_class=SensorStateClass.MEASUREMENT,
        **_DIAG,
    ),
    _d("superheat_target", _ANA, **_KELVIN_DIFF, **_EXPERT),
    _d("superheat_actual", _ANA, **_KELVIN_DIFF, **_EXPERT),
    _d("exv_opening", _ANA, **_PCT, **_EXPERT),
    _d("subcooling_condenser", _ANA, **_KELVIN_DIFF, **_EXPERT),
    _d("inverter_ambient_temperature", _ANA, **_TEMP, **_EXPERT),
    _d("inverter_compressor_temperature", _ANA, **_TEMP, **_EXPERT),
    _d("compressor_motor_current", _ANA, **_CURRENT, **_EXPERT),
    _d(
        "compressor_speed_limit",
        _ANA,
        state_class=SensorStateClass.MEASUREMENT,
        **_EXPERT,
    ),
)


def extract_process_values(
    data: dict[str, PageTables], language: str | None = None
) -> dict[str, float]:
    """
    Resolve the catalog against the parsed pages.

    Only values currently shown by the ISG are returned; absent rows are
    simply not part of the result (the entity then reports "unknown").
    """
    result: dict[str, float] = {}
    for description in PROCESS_VALUE_DESCRIPTIONS:
        value = description.extract(data, language)
        if value is not None:
            result[description.key] = value
    return result


def unknown_labels(data: dict[str, PageTables]) -> dict[str, dict[str, list[str]]]:
    """
    List row labels not covered by any known label (for diagnostics).

    Helps users of not yet supported ISG languages or models to contribute
    the missing entries of ``isg_labels``.
    """
    known = {
        label
        for labels in ROW_LABELS.values()
        for entries in labels.values()
        for label in entries
    }
    result: dict[str, dict[str, list[str]]] = {}
    for page, tables in data.items():
        for heading, rows in tables.items():
            missing = sorted(label for label in rows if label not in known)
            if missing:
                result.setdefault(page, {})[heading] = missing
    return result
