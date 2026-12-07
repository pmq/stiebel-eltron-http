"""
Labels shown by the ISG web UI, per UI language.

The ISG prints table headings and row labels in the language selected on the
ISG (menu SPRACHE / LANGUAGE). To read a value we look for its label in the
detected language first; if that language has no entry yet, every known label
of that value is tried (labels of different languages do not collide).

Several labels per language are allowed, because controller generations use
different wording for the same value (e.g. WPM4 "RÜCKLAUFISTTEMPERATUR WP" vs.
WPM 3i "RÜCKLAUFISTTEMPERATUR").

Contributing a language: download the diagnostics of the integration
(Settings > Devices > Stiebel Eltron ISG > Download diagnostics). The section
"unknown_labels" lists every label the integration did not recognise. Add the
matching entries below, together with a fixture in tests/fixtures.

Status: DEUTSCH verified on WPM4 (v12.2.3) and WPM 3i. ENGLISH, NEDERLANDS and
FRANÇAIS are still to be captured from real devices.
"""

from __future__ import annotations

# Keys are the language names exactly as shown by the ISG language selector
DE = "DEUTSCH"
EN = "ENGLISH"
NL = "NEDERLANDS"
FR = "FRANÇAIS"
SUPPORTED_LANGUAGES = (DE, EN, NL, FR)

LabelMap = dict[str, tuple[str, ...]]

# Table headings (first <th> of a table)
TABLE_LABELS: dict[str, LabelMap] = {
    "process_data": {DE: ("PROZESSDATEN",)},
    "amount_of_heat": {
        DE: ("WÄRMEMENGE",),
        EN: ("AMOUNT OF HEAT",),
        FR: ("QUANTITE DE CHALEUR",),
    },
    "runtime": {DE: ("LAUFZEIT",)},
    "heating": {DE: ("HEIZUNG",)},
    "source": {DE: ("QUELLE",)},
}

# Row labels (left cell of a key/value row), keyed by the sensor key
ROW_LABELS: dict[str, LabelMap] = {
    # INFO > HEAT PUMP > PROCESS DATA
    "compressor_speed_actual": {DE: ("ISTDREHZAHL VERDICHTER",)},
    "compressor_speed_target": {DE: ("SOLLDREHZAHL VERDICHTER",)},
    "source_flow_temperature": {DE: ("VORLAUFTEMPERATUR WÄRMEQUELLE",)},
    "source_return_temperature": {DE: ("RÜCKLAUFTEMPERATUR WÄRMEQUELLE",)},
    "source_pump_power": {DE: ("LEISTUNG WÄRMEQUELLENPUMPE",)},
    "source_pressure": {DE: ("WÄRMEQUELLENDRUCK", "QUELLENDRUCK")},
    "source_temperature": {DE: ("QUELLENTEMPERATUR",)},
    "hp_flow_temperature": {DE: ("VORLAUFTEMPERATUR",)},
    "hp_return_temperature": {DE: ("RÜCKLAUFTEMPERATUR",)},
    "evaporator_temperature": {DE: ("VERDAMPFERTEMPERATUR",)},
    "evaporator_exhaust_air_temperature": {DE: ("VERDAMPFER FORTLUFTTEMPERATUR",)},
    "compressor_inlet_temperature": {DE: ("VERDICHTEREINTRITTSTEMPERATUR",)},
    "intermediate_injection_temperature": {DE: ("ZWISCHENEINSPRITZUNGSTEMP",)},
    "hot_gas_temperature": {DE: ("HEISSGASTEMPERATUR",)},
    "condenser_temperature": {DE: ("VERFLÜSSIGERTEMPERATUR",)},
    "oil_sump_temperature": {DE: ("ÖLSUMPFTEMPERATUR",)},
    "low_pressure": {DE: ("DRUCK NIEDERDRUCK",)},
    "medium_pressure": {DE: ("DRUCK MITTELDRUCK",)},
    "high_pressure": {DE: ("DRUCK HOCHDRUCK",)},
    "hp_volume_flow": {DE: ("WP WASSERVOLUMENSTROM",)},
    "inverter_current": {DE: ("STROM INVERTER",)},
    "inverter_voltage": {DE: ("SPANNUNG INVERTER",)},
    "inverter_power": {DE: ("INVERTER AUFNAHMELEISTUNG",)},
    "fan_power": {DE: ("LÜFTERLEISTUNG RELATIV", "LÜFTERLEISTUNG REL")},
    "evaporator_inlet_temperature": {DE: ("VERDAMPFEREINTRITTSTEMPERATUR",)},
    "expansion_valve_inlet_temperature": {DE: ("EXPANSIONSVENTILEINTRITTSTEMPERATUR",)},
    # INFO > HEAT PUMP > AMOUNT OF HEAT / RUNTIME
    "dhw_heating_energy": {
        DE: ("VD WARMWASSER TAG",),
        EN: ("VD DHW DAY",),
        FR: ("COMP. ECS JOUR",),
    },
    "total_dhw_heating_energy": {
        DE: ("VD WARMWASSER SUMME",),
        EN: ("VD DHW TOTAL",),
        FR: ("COMP. ECS TOTAL",),
    },
    "total_booster_heating_energy": {DE: ("NHZ HEIZEN SUMME",)},
    "total_booster_dhw_energy": {DE: ("NHZ WARMWASSER SUMME",)},
    "runtime_heating": {DE: ("VD HEIZEN",)},
    "runtime_dhw": {DE: ("VD WARMWASSER",)},
    "runtime_defrost": {DE: ("VD ABTAUEN",)},
    "runtime_booster_1": {DE: ("NHZ 1",)},
    "runtime_booster_2": {DE: ("NHZ 2",)},
    "runtime_booster_1_2": {DE: ("NHZ 1/2",)},
    "runtime_passive_cooling": {DE: ("PASSIVKÜHLUNG",)},
    "defrost_starts": {DE: ("STARTS ABTAUEN",)},
    "defrost_duration": {DE: ("ZEIT ABTAUEN",)},
    # INFO > SYSTEM
    "hp_flow_temperature_actual": {DE: ("VORLAUFISTTEMPERATUR WP",)},
    "booster_flow_temperature_actual": {DE: ("VORLAUFISTTEMPERATUR NHZ",)},
    "return_temperature_actual": {
        DE: ("RÜCKLAUFISTTEMPERATUR WP", "RÜCKLAUFISTTEMPERATUR")
    },
    "buffer_temperature": {DE: ("PUFFERISTTEMPERATUR",)},
    "target_buffer_temperature": {DE: ("PUFFERSOLLTEMPERATUR",)},
    "heating_pressure": {DE: ("HEIZUNGSDRUCK",)},
    "heating_volume_flow": {DE: ("VOLUMENSTROM",)},
    "target_room_temperature": {DE: ("SOLLTEMPERATUR 1",)},
    "dew_point_temperature": {DE: ("TAUPUNKTTEMPERATUR 1",)},
    # DIAGNOSIS
    "remaining_standstill": {DE: ("RESTSTILLSTANDSZEIT", "RESTSTILLSTAND")},
    "superheat_target": {DE: ("SOLL-ÜBERHITZUNG SAUGGAS VERDICHTER",)},
    "superheat_actual": {DE: ("IST-ÜBERHITZUNG SAUGGAS VERDICHTER",)},
    "exv_opening": {DE: ("ÖFFUNGSGRAD EXV",)},
    "subcooling_condenser": {DE: ("UNTERK COND",)},
    "inverter_ambient_temperature": {DE: ("UMGEBUNGSTEMPERATUR INVERTER",)},
    "inverter_compressor_temperature": {DE: ("TEMPERATUR INV-VERDICHTER",)},
    "compressor_motor_current": {DE: ("STROM MOTOR",)},
    "compressor_speed_limit": {DE: ("VERDICHTERDREHZAHLGRENZE",)},
}


def candidates(labels: LabelMap, language: str | None) -> tuple[str, ...]:
    """Labels to try: the detected language first, then all others."""
    preferred = labels.get(language or "", ())
    others = tuple(
        label
        for lang, entries in labels.items()
        if lang != language
        for label in entries
    )
    return (*preferred, *others)
