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

Status: DEUTSCH verified on WPM4 (ISG web v12.2.3, ISG connect) and WPM 3i.
ENGLISH (ISG web) and FRANÇAIS (ISG connect 1.6.06) verified on WPL-A heat pumps
for the values they show; DHW labels and NEDERLANDS still need captures.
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
    "process_data": {
        DE: ("PROZESSDATEN",),
        EN: ("PROCESS DATA",),
        FR: ("DONNEES PROCESS",),
    },
    "amount_of_heat": {
        DE: ("WÄRMEMENGE",),
        EN: ("AMOUNT OF HEAT",),
        FR: ("QUANTITE DE CHALEUR",),
    },
    "runtime": {DE: ("LAUFZEIT",), EN: ("RUNTIME",), FR: ("DURÉE FONCTIONNEMENT",)},
    "heating": {DE: ("HEIZUNG",), EN: ("HEATING",), FR: ("CHAUFFAGE",)},
    "source": {DE: ("QUELLE",)},
}

# Row labels (left cell of a key/value row), keyed by the sensor key
ROW_LABELS: dict[str, LabelMap] = {
    # INFO > HEAT PUMP > PROCESS DATA
    "compressor_speed_actual": {
        DE: ("ISTDREHZAHL VERDICHTER",),
        EN: ("ACTUAL COMPRESSOR SPEED",),
        FR: ("VIT ROT REEL COMPRESSEUR",),
    },
    "compressor_speed_target": {
        DE: ("SOLLDREHZAHL VERDICHTER",),
        EN: ("SET COMPRESSOR SPEED",),
        FR: ("CONSIGNE VITESSE COMP.",),
    },
    "source_flow_temperature": {DE: ("VORLAUFTEMPERATUR WÄRMEQUELLE",)},
    "source_return_temperature": {DE: ("RÜCKLAUFTEMPERATUR WÄRMEQUELLE",)},
    "source_pump_power": {DE: ("LEISTUNG WÄRMEQUELLENPUMPE",)},
    "source_pressure": {DE: ("WÄRMEQUELLENDRUCK", "QUELLENDRUCK")},
    "source_temperature": {DE: ("QUELLENTEMPERATUR",)},
    "hp_flow_temperature": {
        DE: ("VORLAUFTEMPERATUR",),
        EN: ("FLOW TEMPERATURE",),
        FR: ("TEMPERATURE DEPART",),
    },
    "hp_return_temperature": {
        DE: ("RÜCKLAUFTEMPERATUR",),
        EN: ("RETURN TEMPERATURE",),
        FR: ("TEMPERATURE RETOUR",),
    },
    "evaporator_temperature": {
        DE: ("VERDAMPFERTEMPERATUR",),
        EN: ("EVAPORATOR TEMPERATURE",),
        FR: ("TEMP. EVAPORATEUR",),
    },
    "evaporator_exhaust_air_temperature": {DE: ("VERDAMPFER FORTLUFTTEMPERATUR",)},
    "compressor_inlet_temperature": {
        DE: ("VERDICHTEREINTRITTSTEMPERATUR",),
        EN: ("COMPRESSOR INLET TEMPERATURE",),
        FR: ("TEMP. ASPIRATION COMP.",),
    },
    "intermediate_injection_temperature": {DE: ("ZWISCHENEINSPRITZUNGSTEMP",)},
    "hot_gas_temperature": {
        DE: ("HEISSGASTEMPERATUR",),
        EN: ("HOT GAS TEMPERATURE",),
        FR: ("TEMP. GAZ CHAUDS",),
    },
    "condenser_temperature": {
        DE: ("VERFLÜSSIGERTEMPERATUR",),
        EN: ("CONDENSER TEMPERATURE",),
        FR: ("TEMPERATURE CONDENSEUR",),
    },
    "oil_sump_temperature": {
        DE: ("ÖLSUMPFTEMPERATUR",),
        EN: ("OIL SUMP TEMPERATURE",),
        FR: ("TEMPERATURE CARTER HUILE",),
    },
    "low_pressure": {
        DE: ("DRUCK NIEDERDRUCK",),
        EN: ("LOW PRESSURE",),
        FR: ("PRESSION BASSE PRESSION",),
    },
    "medium_pressure": {DE: ("DRUCK MITTELDRUCK",)},
    "high_pressure": {
        DE: ("DRUCK HOCHDRUCK",),
        EN: ("HIGH PRESSURE",),
        FR: ("PRESSION HAUTE PRESSION",),
    },
    "hp_volume_flow": {
        DE: ("WP WASSERVOLUMENSTROM",),
        EN: ("WP WATER FLOW RATE",),
        FR: ("DEBIT EAU PAC",),
    },
    "inverter_current": {
        DE: ("STROM INVERTER",),
        EN: ("INVERTER CURRENT",),
        FR: ("INTENSITE INVERTER",),
    },
    "inverter_voltage": {
        DE: ("SPANNUNG INVERTER",),
        EN: ("INVERTER VOLTAGE",),
        FR: ("TENSION INVERTER",),
    },
    "inverter_power": {
        DE: ("INVERTER AUFNAHMELEISTUNG",),
        EN: ("INVERTER POWER",),
        FR: ("PUISS INVERTER",),
    },
    "fan_power": {
        DE: ("LÜFTERLEISTUNG RELATIV", "LÜFTERLEISTUNG REL"),
        EN: ("REL FAN RATE",),
        FR: ("PUISS. DE VENT. RELATIVE",),
    },
    "evaporator_inlet_temperature": {
        DE: ("VERDAMPFEREINTRITTSTEMPERATUR",),
        EN: ("EVAPORATOR INLET TEMPERATURE",),
        FR: ("TEMP. ENTRÉE ÉVAPORATEUR",),
    },
    "expansion_valve_inlet_temperature": {
        DE: ("EXPANSIONSVENTILEINTRITTSTEMPERATUR",),
        EN: ("EXPANSION VALVE INLET TEMPERATURE",),
        FR: ("TEMP. ENTRÉE DÉTENDEUR",),
    },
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
    "total_booster_heating_energy": {
        DE: ("NHZ HEIZEN SUMME",),
        EN: ("NHZ HEATING TOTAL",),
        FR: ("ELEM. CH. NUIT TOTAL",),
    },
    "total_booster_dhw_energy": {DE: ("NHZ WARMWASSER SUMME",)},
    "runtime_heating": {
        DE: ("VD HEIZEN",),
        EN: ("VD HEATING",),
        FR: ("COMP. CHAUFFAGE",),
    },
    "runtime_dhw": {DE: ("VD WARMWASSER",)},
    "runtime_defrost": {
        DE: ("VD ABTAUEN",),
        EN: ("VD DEFROST",),
        FR: ("COMP. DEGIVRAGE",),
    },
    "runtime_booster_1": {DE: ("NHZ 1",), EN: ("NHZ 1",), FR: ("NHZ 1",)},
    "runtime_booster_2": {DE: ("NHZ 2",), EN: ("NHZ 2",), FR: ("NHZ 2",)},
    "runtime_booster_1_2": {DE: ("NHZ 1/2",), EN: ("NHZ 1/2",), FR: ("NHZ 1/2",)},
    "runtime_passive_cooling": {DE: ("PASSIVKÜHLUNG",)},
    "defrost_starts": {
        DE: ("STARTS ABTAUEN",),
        EN: ("DEFROST STARTS",),
        FR: ("DEMARRAGE DEGIVRAGE",),
    },
    "defrost_duration": {
        DE: ("ZEIT ABTAUEN",),
        EN: ("DEFROST TIME",),
        FR: ("DUREE DEGIVRAGE",),
    },
    # INFO > SYSTEM
    "hp_flow_temperature_actual": {DE: ("VORLAUFISTTEMPERATUR WP",)},
    "booster_flow_temperature_actual": {DE: ("VORLAUFISTTEMPERATUR NHZ",)},
    "return_temperature_actual": {
        DE: ("RÜCKLAUFISTTEMPERATUR WP", "RÜCKLAUFISTTEMPERATUR")
    },
    "buffer_temperature": {
        DE: ("PUFFERISTTEMPERATUR",),
        EN: ("ACTUAL BUFFER TEMPERATURE",),
        FR: ("TEMP. REELLE TAMPON",),
    },
    "target_buffer_temperature": {
        DE: ("PUFFERSOLLTEMPERATUR",),
        EN: ("SET BUFFER TEMPERATURE",),
        FR: ("CONSIGNE TEMP. TAMPON",),
    },
    "heating_pressure": {DE: ("HEIZUNGSDRUCK",)},
    "heating_volume_flow": {DE: ("VOLUMENSTROM",)},
    "target_room_temperature": {DE: ("SOLLTEMPERATUR 1",)},
    "dew_point_temperature": {DE: ("TAUPUNKTTEMPERATUR 1",)},
    # DIAGNOSIS
    "remaining_standstill": {DE: ("RESTSTILLSTANDSZEIT", "RESTSTILLSTAND")},
    "superheat_target": {
        DE: ("SOLL-ÜBERHITZUNG SAUGGAS VERDICHTER",),
        EN: ("SET SUPERHEATING, SUCTION GAS, COMPRESSO.",),
        FR: ("CONS. SURCHAUF. ASP. COMP",),
    },
    "superheat_actual": {
        DE: ("IST-ÜBERHITZUNG SAUGGAS VERDICHTER",),
        EN: ("ACTUAL SUPERHEATING, SUCTION GAS, COMPRE.",),
        FR: ("SURCHAUF. RÉEL. ASP. COMP",),
    },
    "exv_opening": {
        DE: ("ÖFFUNGSGRAD EXV",),
        EN: ("OPENING EXV",),
        FR: ("DEGRE OUVERTURE DETENDEUR",),
    },
    "subcooling_condenser": {
        DE: ("UNTERK COND",),
        EN: ("SUPERCOOLING COND",),
        FR: ("SOUS-REFR. RÉEL DU COND.",),
    },
    "inverter_ambient_temperature": {
        DE: ("UMGEBUNGSTEMPERATUR INVERTER",),
        EN: ("AMBIENT TEMP. INVERTER",),
        FR: ("TEMP. AMBIANTE INVERTER",),
    },
    "inverter_compressor_temperature": {
        DE: ("TEMPERATUR INV-VERDICHTER",),
        EN: ("TEMP. INV. COMPRESSOR",),
        FR: ("TEMP. COMPRESSEUR-INV.",),
    },
    "compressor_motor_current": {
        DE: ("STROM MOTOR",),
        EN: ("MOTOR CURRENT",),
        FR: ("COURANT MOTEUR",),
    },
    "compressor_speed_limit": {
        DE: ("VERDICHTERDREHZAHLGRENZE",),
        EN: ("COMPRESSOR SPEED LIMIT",),
        FR: ("LIMITE VITESSE COMP.",),
    },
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
