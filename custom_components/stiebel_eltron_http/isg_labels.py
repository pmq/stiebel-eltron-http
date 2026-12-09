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
ENGLISH, FRANÇAIS and NEDERLANDS verified on a WPE-I brine heat pump (ISG
web v12.2.3) and on air source heat pumps: ENGLISH on a WPL-A (ISG web),
FRANÇAIS on a WPL-A (ISG connect 1.6.06; it words the energy rows differently
than ISG web, both variants are listed), NEDERLANDS on a WPL 25 A (ISG
connect).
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
        NL: ("PROCESGEGEVENS",),
    },
    "amount_of_heat": {
        DE: ("WÄRMEMENGE",),
        EN: ("AMOUNT OF HEAT",),
        FR: ("QUANTITE DE CHALEUR",),
        NL: ("WARMTEHOEVEELHEID",),
    },
    "runtime": {
        DE: ("LAUFZEIT",),
        EN: ("RUNTIME",),
        FR: ("DURÉE FONCTIONNEMENT",),
        NL: ("LOOPTIJD",),
    },
    "heating": {
        DE: ("HEIZUNG",),
        EN: ("HEATING",),
        FR: ("CHAUFFAGE",),
        NL: ("VERWARMING",),
    },
    "source": {DE: ("QUELLE",), EN: ("SOURCE",), FR: ("SOURCE",), NL: ("BRON",)},
    "dhw": {
        DE: ("WARMWASSER",),
        EN: ("DHW",),
        FR: ("EAU CHAUDE SANITAIRE",),
        NL: ("WARM WATER",),
    },
    "power_consumption": {
        DE: ("LEISTUNGSAUFNAHME",),
        EN: ("POWER CONSUMPTION",),
        FR: ("PUISSANCE ABSORBEE",),
        NL: ("VERBRUIK",),
    },
    "starts": {
        DE: ("STARTS",),
        EN: ("STARTS",),
        FR: ("DÉMARRAGES",),
        NL: ("AANT. KEREN STARTEN",),
    },
    "heat_pump_status": {
        DE: ("STATUS WÄRMEPUMPE",),
        EN: ("HEAT PUMP STATUS",),
        FR: ("ETAT POMPE A CHALEUR",),
        NL: ("STATUS WARMTEPOMP",),
    },
    "operating_status": {
        DE: ("BETRIEBSSTATUS",),
        EN: ("OPERATING MODE", "OPERATING STATUS"),
        FR: ("ÉTAT DE FONCTIONNEMENT",),
        NL: ("BEDRIJFSSTATUS",),
    },
    "energy_management": {
        DE: ("ENERGIEMANAGEMENT",),
        EN: ("ENERGIEMANAGEMENT",),
        FR: ("GESTION DE L'ENERGIE",),
        # WPM 3i keeps the English heading on Dutch pages
        NL: ("ENERGIEMANAGEMENT", "ENERGY MANAGEMENT"),
    },
    # INFO > ENERGY BALANCE (WÄRMEMENGE is shared with "amount_of_heat")
    "balance_consumption": {
        DE: ("STROMVERBRAUCH",),
        EN: ("POWER CONSUMPTION",),
        FR: ("CONSOMMATION D\u2019ÉLECTRICITÉ", "CONSOMMATION D'ÉLECTRICITÉ"),
        NL: ("STROOMVERBRUIK",),
    },
    "balance_efficiency": {
        DE: ("EFFIZIENZ",),
        EN: ("EFFICIENCY",),
        FR: ("EFFICACITÉ",),
        NL: ("EFFICIËNTIE",),
    },
}

# Row labels (left cell of a key/value row), keyed by the entity key
ROW_LABELS: dict[str, LabelMap] = {
    "room_temperature": {
        DE: ("ISTTEMPERATUR 1",),
        EN: ("ACTUAL TEMPERATURE 1",),
        FR: ("TEMPERATURE REELLE 1",),
        NL: ("ACTUELE TEMPERATUUR 1",),
    },
    "room_relative_humidity": {
        DE: ("RAUMFEUCHTE 1",),
        EN: ("RELATIVE HUMIDITY 1",),
        FR: ("HYGROMÉTRIE AMBIANTE 1",),
        NL: ("REL LUCHTVOCHTIGHEID 1",),
    },
    "outside_temperature": {
        DE: ("AUSSENTEMPERATUR",),
        EN: ("OUTSIDE TEMPERATURE",),
        FR: ("TEMPERATURE EXTERIEURE",),
        NL: ("BUITENTEMPERATUUR",),
    },
    "dhw_temperature": {
        DE: ("ISTTEMPERATUR",),
        EN: ("ACTUAL TEMPERATURE",),
        FR: ("TEMPERATURE REELLE",),
        NL: ("ACTUELE TEMPERATUUR",),
    },
    "target_dhw_temperature": {
        DE: ("SOLLTEMPERATUR",),
        EN: ("SET TEMPERATURE",),
        FR: ("TEMPERATURE CONSIGNE", "TEMPÉRATURE DE CONSIGNE"),
        NL: ("NOMINALE TEMPERATUUR", "GEVRAAGDE TEMP."),
    },
    "heating_energy": {
        DE: ("VD HEIZEN TAG",),
        EN: ("VD HEATING DAY",),
        FR: ("COMP. CHAUFF. JOUR", "COMP. CHAUFFAGE JOUR"),
        NL: ("VD VERWARMEN DAG",),
    },
    "total_heating_energy": {
        DE: ("VD HEIZEN SUMME",),
        EN: ("VD HEATING TOTAL",),
        FR: ("COMP. CHAUFF. TOTAL", "COMP. CHAUFFAGE TOTAL"),
        NL: ("VD VERWARMEN TOTAAL",),
    },
    "power_consumption": {
        DE: ("VD HEIZEN TAG",),
        EN: ("VD HEATING DAY",),
        FR: ("COMP. CHAUFF. JOUR", "COMP. CHAUFFAGE JOUR"),
        NL: ("VD VERWARMEN DAG",),
    },
    "total_power_consumption": {
        DE: ("VD HEIZEN SUMME",),
        EN: ("VD HEATING TOTAL",),
        FR: ("COMP. CHAUFF. TOTAL", "COMP. CHAUFFAGE TOTAL"),
        NL: ("VD VERWARMEN TOTAAL",),
    },
    "power_consumption_dhw": {
        DE: ("VD WARMWASSER TAG",),
        EN: ("VD DHW DAY",),
        FR: ("COMP. ECS JOUR", "COMP. CH. EAU JOUR"),
        NL: ("VD WARM WATER DAG",),
    },
    "total_power_consumption_dhw": {
        DE: ("VD WARMWASSER SUMME",),
        EN: ("VD DHW TOTAL",),
        FR: ("COMP. ECS TOTAL", "COMP. CH. EAU TOTAL"),
        NL: ("VD WARM WATER TOTAAL",),
    },
    "flow_temperature": {
        DE: ("ISTTEMPERATUR HK 1",),
        EN: ("ACTUAL TEMPERATURE HK 1",),
        FR: ("TEMPERATURE REELLE CC 1", "TEMPERATURE REELLE HK 1"),
        NL: ("ACTUELE TEMPERATUUR HK 1", "ACTUELE TEMPERATUUR HK1"),
    },
    "target_flow_temperature": {
        DE: ("SOLLTEMPERATUR HK 1",),
        EN: ("SET TEMPERATURE HK 1",),
        FR: ("CONSIGNE TEMP. CC1", "TEMPERATURE CONS. HK 1"),
        NL: ("GEVRAAGDE TEMP. HK 1",),
    },
    "compressor_starts": {
        DE: ("VERDICHTER",),
        EN: ("COMPRESSOR",),
        FR: ("COMPRESSEUR",),
        NL: ("COMPRESSOR",),
    },
    "compressor_status": {
        DE: ("VERDICHTER",),
        EN: ("COMPRESSOR",),
        FR: ("COMPRESSEUR",),
        NL: ("COMPRESSOR",),
    },
    "auxiliary_heater_status": {
        DE: ("BEGLEITHEIZUNG",),
        EN: ("AUXILIARY HEATER",),
    },
    "booster_heater_1_status": {
        DE: ("NHZ STUFE 1",),
        EN: ("BOOSTER HEATER STAGE 1",),
    },
    "booster_heater_2_status": {
        DE: ("NHZ STUFE 2",),
        EN: ("BOOSTER HEATER STAGE 2",),
    },
    "defrost_status": {
        DE: ("ABTAUEN",),
        EN: ("DEFROST",),
        FR: ("DEGIVRAGE",),
        NL: ("ONTDOOIEN",),
    },
    "compressor_speed_actual": {
        DE: ("ISTDREHZAHL VERDICHTER",),
        EN: ("ACTUAL COMPRESSOR SPEED",),
        FR: ("VIT ROT REEL COMPRESSEUR",),
        NL: ("ACTUEEL TOERENTAL COMP",),
    },
    "compressor_speed_target": {
        DE: ("SOLLDREHZAHL VERDICHTER",),
        EN: ("SET COMPRESSOR SPEED",),
        FR: ("CONSIGNE VITESSE COMP.",),
        NL: ("GEVRAAGD TOERENTAL COMP.",),
    },
    "source_flow_temperature": {
        DE: ("VORLAUFTEMPERATUR WÄRMEQUELLE",),
        EN: ("HEAT SOURCE FLOW TEMPERATURE",),
        FR: ("TEMP. DÉPART SOURCE",),
        NL: ("AANVOERTEMPERATUUR BRON",),
    },
    "source_return_temperature": {
        DE: ("RÜCKLAUFTEMPERATUR WÄRMEQUELLE",),
        EN: ("HEAT SOURCE RETURN TEMPERATURE",),
        FR: ("TEMP. RETOUR SOURCE",),
        NL: ("RETOURTEMPERATUUR BRON",),
    },
    "source_pump_power": {
        DE: ("LEISTUNG WÄRMEQUELLENPUMPE",),
        EN: ("HEAT SOURCE PUMP RATE",),
        FR: ("PUISS. CIRCULATEUR SOURCE",),
        NL: ("VERMOGEN BRONPOMP",),
    },
    "source_pressure": {
        DE: ("WÄRMEQUELLENDRUCK", "QUELLENDRUCK"),
        EN: ("HEAT SOURCE PRESSURE", "SOURCE PRESSURE"),
        FR: ("PRESSION SOURCE",),
        NL: ("DRUK BRON", "BRONDRUK"),
    },
    "source_temperature": {
        DE: ("QUELLENTEMPERATUR",),
        EN: ("SOURCE TEMPERATURE",),
        FR: ("TEMPERATURE SOURCE",),
        NL: ("BRONTEMPERATUUR",),
    },
    "hp_flow_temperature": {
        DE: ("VORLAUFTEMPERATUR",),
        EN: ("FLOW TEMPERATURE",),
        FR: ("TEMPERATURE DEPART",),
        NL: ("AANVOERTEMPERATUUR",),
    },
    "hp_return_temperature": {
        DE: ("RÜCKLAUFTEMPERATUR",),
        EN: ("RETURN TEMPERATURE",),
        FR: ("TEMPERATURE RETOUR",),
        NL: ("RETOURTEMPERATUUR",),
    },
    "evaporator_temperature": {
        DE: ("VERDAMPFERTEMPERATUR",),
        EN: ("EVAPORATOR TEMPERATURE",),
        FR: ("TEMP. EVAPORATEUR",),
        NL: ("VERDAMPERTEMPERATUUR",),
    },
    "evaporator_exhaust_air_temperature": {
        DE: ("VERDAMPFER FORTLUFTTEMPERATUR",),
        EN: ("EVAPORATOR EXHAUST AIR TEMPERATURE",),
        FR: ("ÉVAPORATEUR TEMPÉRATURE DE L\u2019AIR REJ.",),
        NL: ("VERDAMPER UITLAATLUCHTTEMPERATUUR",),
    },
    "compressor_inlet_temperature": {
        DE: ("VERDICHTEREINTRITTSTEMPERATUR",),
        EN: ("COMPRESSOR INLET TEMPERATURE",),
        FR: ("TEMP. ASPIRATION COMP.",),
        NL: ("INGANGSTEMPERATUUR COMPRESSOR",),
    },
    "intermediate_injection_temperature": {
        DE: ("ZWISCHENEINSPRITZUNGSTEMP",),
        EN: ("INTERMEDIATE INJ TEMP",),
        FR: ("TEMPERATURE INJECT. INTER",),
        NL: ("TUSSENINJECTIETEMPERATUUR",),
    },
    "hot_gas_temperature": {
        DE: ("HEISSGASTEMPERATUR",),
        EN: ("HOT GAS TEMPERATURE",),
        FR: ("TEMP. GAZ CHAUDS",),
        NL: ("PERSGASTEMPERATUUR",),
    },
    "condenser_temperature": {
        DE: ("VERFLÜSSIGERTEMPERATUR",),
        EN: ("CONDENSER TEMPERATURE",),
        FR: ("TEMPERATURE CONDENSEUR",),
        NL: ("CONDENSORTEMPERATUUR",),
    },
    "oil_sump_temperature": {
        DE: ("ÖLSUMPFTEMPERATUR",),
        EN: ("OIL SUMP TEMPERATURE",),
        FR: ("TEMPERATURE CARTER HUILE",),
        NL: ("OLIECARTERTEMPERATUUR",),
    },
    "low_pressure": {
        DE: ("DRUCK NIEDERDRUCK",),
        EN: ("LOW PRESSURE",),
        FR: ("PRESSION BASSE PRESSION",),
        NL: ("DRUK LAGEDRUK",),
    },
    "medium_pressure": {
        DE: ("DRUCK MITTELDRUCK",),
        EN: ("MEAN PRESSURE",),
        FR: ("PRESSION MOY. PRESSION",),
        NL: ("DRUK GEMIDDELDE DRUK",),
    },
    "high_pressure": {
        DE: ("DRUCK HOCHDRUCK",),
        EN: ("HIGH PRESSURE",),
        FR: ("PRESSION HAUTE PRESSION",),
        NL: ("DRUK HOGEDRUK",),
    },
    "hp_volume_flow": {
        DE: ("WP WASSERVOLUMENSTROM",),
        EN: ("WP WATER FLOW RATE",),
        FR: ("DEBIT EAU PAC",),
        NL: ("WP WATERDEBIET",),
    },
    "inverter_current": {
        DE: ("STROM INVERTER",),
        EN: ("INVERTER CURRENT",),
        FR: ("INTENSITE INVERTER",),
        NL: ("STROOM INVERTER",),
    },
    "inverter_voltage": {
        DE: ("SPANNUNG INVERTER",),
        EN: ("INVERTER VOLTAGE",),
        FR: ("TENSION INVERTER",),
        NL: ("SPANNING INVERTER",),
    },
    "inverter_power": {
        DE: ("INVERTER AUFNAHMELEISTUNG",),
        EN: ("INVERTER POWER",),
        FR: ("PUISS INVERTER",),
        NL: ("INVERTER POWER",),
    },
    "fan_power": {
        DE: ("LÜFTERLEISTUNG RELATIV", "LÜFTERLEISTUNG REL"),
        EN: ("REL FAN RATE", "RELATIVE FAN SPEED"),
        FR: ("PUISS. DE VENT. RELATIVE", "PUISS. REEL. VENTILATEUR"),
        NL: ("VENTILATORVERM REL",),
    },
    "evaporator_inlet_temperature": {
        DE: ("VERDAMPFEREINTRITTSTEMPERATUR",),
        EN: ("EVAPORATOR INLET TEMPERATURE",),
        FR: ("TEMP. ENTRÉE ÉVAPORATEUR",),
        NL: ("INGANGSTEMPERATUUR VERDAMPER",),
    },
    "expansion_valve_inlet_temperature": {
        DE: ("EXPANSIONSVENTILEINTRITTSTEMPERATUR",),
        EN: ("EXPANSION VALVE INLET TEMPERATURE",),
        FR: ("TEMP. ENTRÉE DÉTENDEUR",),
        NL: ("INGANGSTEMPERATUUR EXPANSIEVENTIEL",),
    },
    "dhw_heating_energy": {
        DE: ("VD WARMWASSER TAG",),
        EN: ("VD DHW DAY",),
        FR: ("COMP. ECS JOUR", "COMP. CH. EAU JOUR"),
        NL: ("VD WARM WATER DAG",),
    },
    "total_dhw_heating_energy": {
        DE: ("VD WARMWASSER SUMME",),
        EN: ("VD DHW TOTAL",),
        FR: ("COMP. ECS TOTAL", "COMP. CH. EAU TOTAL"),
        NL: ("VD WARM WATER TOTAAL",),
    },
    "total_booster_heating_energy": {
        DE: ("NHZ HEIZEN SUMME",),
        EN: ("NHZ HEATING TOTAL",),
        FR: ("ELEM. CH. NUIT TOTAL", "NHZ CHAUFFAGE TOTAL"),
        NL: ("NHZ VERWARMEN TOTAAL",),
    },
    "total_booster_dhw_energy": {
        DE: ("NHZ WARMWASSER SUMME",),
        EN: ("NHZ DHW TOTAL",),
        FR: ("NHZ ECS TOTAL", "EL. CH. EAU N. TOTAL"),
        NL: ("NHZ WARM WATER TOTAAL",),
    },
    "runtime_heating": {
        DE: ("VD HEIZEN",),
        EN: ("VD HEATING",),
        FR: ("COMP. CHAUFFAGE",),
        NL: ("VD VERWARMEN",),
    },
    "runtime_dhw": {
        DE: ("VD WARMWASSER",),
        EN: ("VD DHW",),
        FR: ("COMP. ECS",),
        NL: ("VD WARM WATER",),
    },
    "runtime_defrost": {
        DE: ("VD ABTAUEN",),
        EN: ("VD DEFROST",),
        FR: ("COMP. DEGIVRAGE",),
        NL: ("VD ONTDOOIEN",),
    },
    "runtime_booster_1": {
        DE: ("NHZ 1",),
        EN: ("NHZ 1",),
        FR: ("NHZ 1",),
        NL: ("NHZ 1",),
    },
    "runtime_booster_2": {
        DE: ("NHZ 2",),
        EN: ("NHZ 2",),
        FR: ("NHZ 2",),
        NL: ("NHZ 2",),
    },
    "runtime_booster_1_2": {
        DE: ("NHZ 1/2",),
        EN: ("NHZ 1/2",),
        FR: ("NHZ 1/2",),
        NL: ("NHZ 1/2",),
    },
    "runtime_passive_cooling": {
        DE: ("PASSIVKÜHLUNG",),
        EN: ("PASSIVE COOLING",),
        FR: ("RAFRAICHISSEMENT PASSIF",),
        NL: ("PASSIEVE KOELING",),
    },
    "defrost_starts": {
        DE: ("STARTS ABTAUEN",),
        EN: ("DEFROST STARTS",),
        FR: ("DEMARRAGE DEGIVRAGE",),
        NL: ("BEGIN ONTDOOIEN",),
    },
    "defrost_duration": {
        DE: ("ZEIT ABTAUEN",),
        EN: ("DEFROST TIME",),
        FR: ("DUREE DEGIVRAGE",),
        NL: ("TIJD ONTDOOIEN",),
    },
    "hp_flow_temperature_actual": {
        DE: ("VORLAUFISTTEMPERATUR WP",),
        EN: ("ACTUAL FLOW TEMPERATURE WP",),
        FR: ("TEMP. DEPART REELLE PAC", "TEMP. DEPART REELLE WP"),
        NL: ("ACTUELE AANVOERTEMP. WP",),
    },
    "booster_flow_temperature_actual": {
        DE: ("VORLAUFISTTEMPERATUR NHZ",),
        EN: ("ACTUAL FLOW TEMPERATURE NHZ",),
        FR: ("TEMP. DEPART REELLE NHZ",),
        NL: ("ACTUELE AANVOERTEMP. NHZ",),
    },
    "return_temperature_actual": {
        DE: ("RÜCKLAUFISTTEMPERATUR WP", "RÜCKLAUFISTTEMPERATUR"),
        EN: ("ACTUAL RETURN TEMPERATURE WP", "ACTUAL RETURN TEMPERATURE"),
        FR: ("TEMP. REELLE RETOUR PAC", "TEMP. REELLE RETOUR"),
        NL: ("ACTUELE RETOURTEMPERATUUR WP", "ACTUELE RETOURTEMPERATUUR"),
    },
    "buffer_temperature": {
        DE: ("PUFFERISTTEMPERATUR",),
        EN: ("ACTUAL BUFFER TEMPERATURE",),
        FR: ("TEMP. REELLE TAMPON",),
        NL: ("ACTUELE BUFFERTEMPERATUUR",),
    },
    "target_buffer_temperature": {
        DE: ("PUFFERSOLLTEMPERATUR",),
        EN: ("SET BUFFER TEMPERATURE",),
        FR: ("CONSIGNE TEMP. TAMPON", "TEMP. CONSIGNE TAMPON"),
        NL: ("GEVRAAGDE BUFFERTEMP",),
    },
    "heating_pressure": {
        DE: ("HEIZUNGSDRUCK",),
        EN: ("HEATING PRESSURE",),
        FR: ("PRESSION CHAUFFAGE",),
        NL: ("VERWARMINGSDRUK",),
    },
    "heating_volume_flow": {
        DE: ("VOLUMENSTROM",),
        EN: ("FLOW RATE",),
        FR: ("DÉBIT VOLUMIQUE", "DEBIT VOLUMIQUE"),
        NL: ("DEBIET",),
    },
    "target_room_temperature": {
        DE: ("SOLLTEMPERATUR 1",),
        EN: ("SET TEMPERATURE 1",),
        FR: ("CONSIGNE TEMP. 1",),
        NL: ("GEVRAAGDE TEMP. 1",),
    },
    "dew_point_temperature": {
        DE: ("TAUPUNKTTEMPERATUR 1",),
        EN: ("DEW POINT TEMPERATURE 1",),
        FR: ("TEMP. POINT DE ROSEE 1",),
        NL: ("DAUWPUNTTEMPERATUUR 1",),
    },
    "remaining_standstill": {
        DE: ("RESTSTILLSTANDSZEIT", "RESTSTILLSTAND"),
        EN: ("REST IDLE TIME", "REMAINING IDLE TIME"),
        FR: ("TEMPS D\u2019ARRÊT RESTANT", "TEMPO. RESTANTE"),
        NL: ("RESTSTILSTANDTIJD", "RESTSTILSTAND"),
    },
    "superheat_target": {
        DE: ("SOLL-ÜBERHITZUNG SAUGGAS VERDICHTER",),
        EN: ("SET SUPERHEATING, SUCTION GAS, COMPRESSO.",),
        FR: ("CONS. SURCHAUF. ASP. COMP",),
        NL: ("NOMINALE OVERVERHITTING ZUIGGAS COMPRESS.",),
    },
    "superheat_actual": {
        DE: ("IST-ÜBERHITZUNG SAUGGAS VERDICHTER",),
        EN: ("ACTUAL SUPERHEATING, SUCTION GAS, COMPRE.",),
        FR: ("SURCHAUF. RÉEL. ASP. COMP",),
        NL: ("ACTUELE OVERVERHITTING ZUIGGAS COMPRESSO.",),
    },
    "exv_opening": {
        DE: ("ÖFFUNGSGRAD EXV",),
        EN: ("OPENING EXV",),
        FR: ("DEGRE OUVERTURE DETENDEUR",),
        NL: ("OPENINGSGRAAD EXV",),
    },
    "subcooling_condenser": {
        DE: ("UNTERK COND", "IST UNTERKÜHLUNG VERFLÜSSIGER"),
        EN: ("SUPERCOOLING COND", "ACTUAL SUB-COOLING CONDENSER"),
        FR: ("SOUS-REFR. RÉEL DU COND.", "SOUS REFROID. COND."),
        NL: ("ACT ONDERKOELING CONDENS", "ONDERKOELING CONDENSOR"),
    },
    "inverter_ambient_temperature": {
        DE: ("UMGEBUNGSTEMPERATUR INVERTER",),
        EN: ("AMBIENT TEMP. INVERTER",),
        FR: ("TEMP. AMBIANTE INVERTER",),
        NL: ("OMGEVINGSTEMP. INVERTER",),
    },
    "inverter_compressor_temperature": {
        DE: ("TEMPERATUR INV-VERDICHTER",),
        EN: ("TEMP. INV. COMPRESSOR",),
        FR: ("TEMP. COMPRESSEUR-INV.",),
        NL: ("TEMP. INV-COMPRESSOR",),
    },
    "compressor_motor_current": {
        DE: ("STROM MOTOR",),
        EN: ("MOTOR CURRENT",),
        FR: ("COURANT MOTEUR",),
        NL: ("STROOM MOTOR",),
    },
    "compressor_speed_limit": {
        DE: ("VERDICHTERDREHZAHLGRENZE",),
        EN: ("COMPRESSOR SPEED LIMIT",),
        FR: ("LIMITE VITESSE COMP.",),
        NL: ("TOERENTALGRENS COMPRESSOR",),
    },
    "superheat_ze_target": {
        DE: ("SOLL-ÜBERHITZUNG SG V-ZE",),
        EN: ("SET SUPERHTG SG V ZE",),
        FR: ("CONS SURCH ASP C-INJ INT",),
        NL: ("GEVR. OVERVERHIT SG V-ZE",),
    },
    "superheat_ze_actual": {
        DE: ("IST-ÜBERHITZUNG SG V-ZE",),
        EN: ("ACTUAL SUPERHTG SG V ZE",),
        FR: ("SURCH REEL ASP. C-INJ INT",),
        NL: ("ACT OVERVERHIT SG V-ZE",),
    },
    "exv_ze_opening": {
        DE: ("ÖFFUNGSGRAD EXV ZE",),
        EN: ("OPENING EXV ZE",),
        FR: ("DEG. OUV. DET. INJ. INTER",),
        NL: ("OPENINGSGRAAD EXV ZE",),
    },
    "heat_heating_24h": {
        DE: ("HEIZEN 1-24 H",),
        EN: ("HEATING 1-24 H",),
        FR: ("CHAUFFAGE 1-24 H",),
        NL: ("VERWARMEN 1-24 H",),
    },
    "heat_heating_12m": {
        DE: ("HEIZEN 1-12 M",),
        EN: ("HEATING 1-12 M",),
        FR: ("CHAUFFAGE 1-12 M",),
        NL: ("VERWARMEN 1-12 M",),
    },
    "heat_heating_prev_12m": {
        DE: ("HEIZEN 13-24 M",),
        EN: ("HEATING 13-24 M",),
        FR: ("CHAUFFAGE 13-24 M",),
        NL: ("VERWARMEN 13-24 M",),
    },
    "heat_dhw_24h": {
        DE: ("WARMWASSER 1-24 H",),
        EN: ("DHW 1-24 H",),
        FR: ("EAU CHAUDE SANITAIRE 1-24 H",),
        NL: ("WARM WATER 1-24 H",),
    },
    "heat_dhw_12m": {
        DE: ("WARMWASSER 1-12 M",),
        EN: ("DHW 1-12 M",),
        FR: ("EAU CHAUDE SANITAIRE 1-12 M",),
        NL: ("WARM WATER 1-12 M",),
    },
    "heat_dhw_prev_12m": {
        DE: ("WARMWASSER 13-24 M",),
        EN: ("DHW 13-24 M",),
        FR: ("EAU CHAUDE SANITAIRE 13-24 M",),
        NL: ("WARM WATER 13-24 M",),
    },
    "consumption_heating_24h": {
        DE: ("HEIZEN 1-24 H",),
        EN: ("HEATING 1-24 H",),
        FR: ("CHAUFFAGE 1-24 H",),
        NL: ("VERWARMEN 1-24 H",),
    },
    "consumption_heating_12m": {
        DE: ("HEIZEN 1-12 M",),
        EN: ("HEATING 1-12 M",),
        FR: ("CHAUFFAGE 1-12 M",),
        NL: ("VERWARMEN 1-12 M",),
    },
    "consumption_heating_prev_12m": {
        DE: ("HEIZEN 13-24 M",),
        EN: ("HEATING 13-24 M",),
        FR: ("CHAUFFAGE 13-24 M",),
        NL: ("VERWARMEN 13-24 M",),
    },
    "consumption_dhw_24h": {
        DE: ("WARMWASSER 1-24 H",),
        EN: ("DHW 1-24 H",),
        FR: ("EAU CHAUDE SANITAIRE 1-24 H",),
        NL: ("WARM WATER 1-24 H",),
    },
    "consumption_dhw_12m": {
        DE: ("WARMWASSER 1-12 M",),
        EN: ("DHW 1-12 M",),
        FR: ("EAU CHAUDE SANITAIRE 1-12 M",),
        NL: ("WARM WATER 1-12 M",),
    },
    "consumption_dhw_prev_12m": {
        DE: ("WARMWASSER 13-24 M",),
        EN: ("DHW 13-24 M",),
        FR: ("EAU CHAUDE SANITAIRE 13-24 M",),
        NL: ("WARM WATER 13-24 M",),
    },
    "efficiency_heating_24h": {
        DE: ("HEIZEN 1-24 H",),
        EN: ("HEATING 1-24 H",),
        FR: ("CHAUFFAGE 1-24 H",),
        NL: ("VERWARMEN 1-24 H",),
    },
    "efficiency_heating_12m": {
        DE: ("HEIZEN 1-12 M",),
        EN: ("HEATING 1-12 M",),
        FR: ("CHAUFFAGE 1-12 M",),
        NL: ("VERWARMEN 1-12 M",),
    },
    "efficiency_heating_prev_12m": {
        DE: ("HEIZEN 13-24 M",),
        EN: ("HEATING 13-24 M",),
        FR: ("CHAUFFAGE 13-24 M",),
        NL: ("VERWARMEN 13-24 M",),
    },
    "efficiency_dhw_24h": {
        DE: ("WARMWASSER 1-24 H",),
        EN: ("DHW 1-24 H",),
        FR: ("EAU CHAUDE SANITAIRE 1-24 H",),
        NL: ("WARM WATER 1-24 H",),
    },
    "efficiency_dhw_12m": {
        DE: ("WARMWASSER 1-12 M",),
        EN: ("DHW 1-12 M",),
        FR: ("EAU CHAUDE SANITAIRE 1-12 M",),
        NL: ("WARM WATER 1-12 M",),
    },
    "efficiency_dhw_prev_12m": {
        DE: ("WARMWASSER 13-24 M",),
        EN: ("DHW 13-24 M",),
        FR: ("EAU CHAUDE SANITAIRE 13-24 M",),
        NL: ("WARM WATER 13-24 M",),
    },
    "heating_mode": {
        DE: ("HEIZEN",),
        EN: ("HEATING",),
        FR: ("CHAUFFAGE",),
    },
    "heating_circuit_1_pump": {
        DE: ("HEIZKREIS 1 PUMPE", "HEIZKREISPUMPE", "HEIZKREISPUMPE 1"),
        EN: ("HEATING CIRCUIT 1 PUMP", "HEATING CIRCUIT PUMP 1"),
        FR: (
            "CIRCULATEUR CHAUFF 1",
            "CIRCULATEUR CIRC. CHAUFFAGE 1",
            "CIRCULATEUR CHAUFF",
        ),
        NL: ("VERWARMINGSCIRCUIT 1 POMP", "VERW-CIRCULATIE-POMP 1"),
    },
    "buffer_charging_pump_1": {
        DE: ("PUFFERLADEPUMPE 1", "PUFFERLADEPUMPE"),
        EN: ("BUFFER CHARGING PUMP 1", "BUFFER CHARGING PUMP"),
        FR: ("CIRCULAT. PAC-TAMPON 1", "CIRCULAT. PAC-TAMPON"),
        NL: ("BUFFERPOMP 1", "BUFFERPOMP"),
    },
    "source_pump": {
        DE: ("QUELLENPUMPE", "WÄRMEQUELLENPUMPE"),
        EN: ("SOURCE PUMP", "HEAT SOURCE PUMP"),
        FR: ("CIRCULATEUR SOURCE",),
        NL: ("BRONPOMP",),
    },
    "inverter_power_supply": {
        DE: ("NETZVERSORGUNG INVERTER",),
        EN: ("INVERTER POWER SUPPLY",),
        FR: ("ALIM. SECTEUR INVERTER",),
        NL: ("NETVOEDING INVERTER",),
    },
    "passive_cooling_valve": {
        DE: ("PASSIVKÜHLVENTIL HEIZEN",),
        EN: ("PASSIVE COOLING VALVE, HEATING",),
        FR: ("BY-PASS FOID PASSIF CHFGE",),
        NL: ("PASSIEF KOELVENTIEL VERWARMEN",),
    },
    "dhw_mode": {
        DE: ("WARMWASSERBETRIEB", "WARMWASSERBEREITUNG"),
        EN: ("DHW MODE", "DHW HEATING"),
        FR: ("MODE ECS",),
        NL: ("WARMWATERBEDRIJF",),
    },
    "dhw_valve": {
        DE: ("WARMWASSERVENTIL",),
        EN: ("DHW VALVE",),
        FR: ("VANNE ECS",),
        NL: ("WARMWATERVENTIEL",),
    },
    "dhw_charging_pump": {
        DE: ("WARMWASSERLADEPUMPE",),
        EN: ("DHW CHARGING PUMP",),
    },
    "oil_sump_heater": {
        DE: ("ÖLSUMPFHEIZUNG",),
    },
    "reversing_valve": {
        DE: ("KÄLTEKREISUMKEHRVENTIL",),
        FR: ("VANNE INVERS. CIRC. FRIGO",),
        NL: ("OMKEERVENTIEL KOELCIRCUIT",),
    },
    "fault": {
        DE: ("STÖRUNG",),
        EN: ("FAULT",),
        FR: ("DEFAUT",),
        NL: ("STORING",),
    },
}

# Rows of the ISG table on Diagnosis > System (ISG connect: always English)
VERSION_LABELS: dict[str, LabelMap] = {
    "major": {
        DE: ("Hauptversionsnummer",),
        EN: ("Major version",),
        FR: ("NUMERO VERSION PRINCIPALE",),
    },
    "minor": {
        DE: ("Nebenversionsnummer",),
        EN: ("Minor version",),
        FR: ("NUMERO VERSION AUXILIAIRE",),
    },
    "revision": {DE: ("Revisionsnummer",), EN: ("Revision",), FR: ("NUMERO REVISION",)},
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
