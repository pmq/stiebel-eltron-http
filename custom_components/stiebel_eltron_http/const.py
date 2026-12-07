"""Constants for stiebel_eltron_http."""

from logging import Logger, getLogger

LOGGER: Logger = getLogger(__package__)

DOMAIN = "stiebel_eltron_http"
HTTP_CONNECTION_TIMEOUT = 30  # seconds

# Magic strings in the ISG web interface
EXPECTED_HTML_TITLE = "STIEBEL ELTRON Reglersteuerung"  # hardcoded title in all langs
EXPECTED_TECALOR_HTML_TITLE = "TECALOR Reglersteuerung"  # title for Tecalor branded ISG
ICON_ON_SRC = "ste-symbol_an-"  # icon src path start for "on" (as in on/off) icons
LANGUAGE_DIV_CLASS = "eingestelle_sprache"  # div class name containing current language

# URL subpaths
INFO_SYSTEM_PATH = "/?s=1,0"
INFO_HEATPUMP_PATH = "/?s=1,1"
DIAGNOSIS_SYSTEM_STATUS_PATH = "/?s=2,0"
DIAGNOSIS_HEAT_PUMP_STATUS_PATH = "/?s=2,2"
DIAGNOSIS_ANALYSIS_PATH = "/?s=2,4"
DIAGNOSIS_SYSTEM_PATH = "/?s=2,7"
PROFILE_NETWORK_PATH = "/?s=5,0"

# Sensor keys
ROOM_TEMPERATURE_KEY = "room_temperature"
ROOM_HUMIDITY_KEY = "room_relative_humidity"
OUTSIDE_TEMPERATURE_KEY = "outside_temperature"
DHW_TEMPERATURE_KEY = "dhw_temperature"
TARGET_DHW_TEMPERATURE_KEY = "target_dhw_temperature"
TOTAL_HEATING_KEY = "total_heating_energy"
TOTAL_POWER_CONSUMPTION_KEY = "total_power_consumption"
TOTAL_POWER_CONSUMPTION_DHW_KEY = "total_power_consumption_dhw"
HEATING_KEY = "heating_energy"
POWER_CONSUMPTION_KEY = "power_consumption"
POWER_CONSUMPTION_DHW_KEY = "power_consumption_dhw"
FLOW_TEMPERATURE_KEY = "flow_temperature"
TARGET_FLOW_TEMPERATURE_KEY = "target_flow_temperature"
COMPRESSOR_STARTS_KEY = "compressor_starts"
COMPRESSOR_STATUS_KEY = "compressor_status"
AUXILIARY_HEATER_STATUS_KEY = "auxiliary_heater_status"
BOOSTER_HEATER_1_STATUS_KEY = "booster_heater_1_status"
BOOSTER_HEATER_2_STATUS_KEY = "booster_heater_2_status"
DEFROST_STATUS_KEY = "defrost_status"

# Other keys
MAC_ADDRESS_KEY = "mac_address"

# Text markers in the different ISG languages
FIELDS_I18N = {
    "ENGLISH": {
        "MAJOR_VERSION": "Major version",
        "MINOR_VERSION": "Minor version",
        "REVISION": "Revision",
        "ACTUAL TEMPERATURE 1": "ACTUAL TEMPERATURE 1",
        "RELATIVE HUMIDITY 1": "RELATIVE HUMIDITY 1",
        "OUTSIDE TEMPERATURE": "OUTSIDE TEMPERATURE",
        "DHW": "DHW",
        "DHW ACTUAL TEMPERATURE": "ACTUAL TEMPERATURE",
        "DHW SET TEMPERATURE": "SET TEMPERATURE",
        "AMOUNT OF HEAT": "AMOUNT OF HEAT",
        "POWER CONSUMPTION": "POWER CONSUMPTION",
        "VD HEATING DAY": "VD HEATING DAY",
        "VD DHW DAY": "VD DHW DAY",
        "VD HEATING TOTAL": "VD HEATING TOTAL",
        "VD DHW TOTAL": "VD DHW TOTAL",
        "ACTUAL TEMPERATURE HK 1": "ACTUAL TEMPERATURE HK 1",
        "SET TEMPERATURE HK 1": "SET TEMPERATURE HK 1",
        "STARTS": "STARTS",
        "COMPRESSOR": "COMPRESSOR",
        "HEAT PUMP STATUS": "HEAT PUMP STATUS",
        "AUXILIARY HEATER": "AUXILIARY HEATER",
        "BOOSTER HEATER STAGE 1": "BOOSTER HEATER STAGE 1",
        "BOOSTER HEATER STAGE 2": "BOOSTER HEATER STAGE 2",
        "OPERATING MODE": "OPERATING MODE",
        "DEFROST": "DEFROST",
    },
    "DEUTSCH": {
        "MAJOR_VERSION": "Hauptversionsnummer",
        "MINOR_VERSION": "Nebenversionsnummer",
        "REVISION": "Revisionsnummer",
        "ACTUAL TEMPERATURE 1": "ISTTEMPERATUR 1",
        "RELATIVE HUMIDITY 1": "RAUMFEUCHTE 1",
        "OUTSIDE TEMPERATURE": "AUSSENTEMPERATUR",
        "DHW": "WARMWASSER",
        "DHW ACTUAL TEMPERATURE": "ISTTEMPERATUR",
        "DHW SET TEMPERATURE": "SOLLTEMPERATUR",
        "AMOUNT OF HEAT": "WÄRMEMENGE",
        "POWER CONSUMPTION": "LEISTUNGSAUFNAHME",
        "VD HEATING DAY": "VD HEIZEN TAG",
        "VD DHW DAY": "VD WARMWASSER TAG",
        "VD HEATING TOTAL": "VD HEIZEN SUMME",
        "VD DHW TOTAL": "VD WARMWASSER SUMME",
        "ACTUAL TEMPERATURE HK 1": "ISTTEMPERATUR HK 1",
        "SET TEMPERATURE HK 1": "SOLLTEMPERATUR HK 1",
        "STARTS": "STARTS",
        "COMPRESSOR": "VERDICHTER",
        "HEAT PUMP STATUS": "STATUS WÄRMEPUMPE",
        "AUXILIARY HEATER": "BEGLEITHEIZUNG",
        "BOOSTER HEATER STAGE 1": "NHZ STUFE 1",
        "BOOSTER HEATER STAGE 2": "NHZ STUFE 2",
        "OPERATING MODE": "BETRIEBSSTATUS",
        "DEFROST": "ABTAUEN",
    },
    "FRANÇAIS": {
        "MAJOR_VERSION": "NUMERO VERSION PRINCIPALE",
        "MINOR_VERSION": "NUMERO VERSION AUXILIAIRE",
        "REVISION": "NUMERO REVISION",
        "ACTUAL TEMPERATURE 1": "TEMPERATURE REELLE 1",
        "RELATIVE HUMIDITY 1": "HYGROMÉTRIE AMBIANTE 1",
        "OUTSIDE TEMPERATURE": "TEMPERATURE EXTERIEURE",
        "DHW": "EAU CHAUDE SANITAIRE",
        "DHW ACTUAL TEMPERATURE": "TEMPERATURE REELLE",
        "DHW SET TEMPERATURE": "TEMPERATURE CONSIGNE",
        "AMOUNT OF HEAT": "QUANTITE DE CHALEUR",
        "POWER CONSUMPTION": "PUISSANCE ABSORBEE",
        "VD HEATING DAY": "COMP. CHAUFF. JOUR",  # verified, see issue #93
        "VD DHW DAY": "COMP. ECS JOUR",
        "VD HEATING TOTAL": "COMP. CHAUFF. TOTAL",  # verified, see issue #93
        "VD DHW TOTAL": "COMP. ECS TOTAL",
        "ACTUAL TEMPERATURE HK 1": "TEMPERATURE REELLE CC 1",
        "SET TEMPERATURE HK 1": "CONSIGNE TEMP. CC1",
        "STARTS": "DÉMARRAGES",
        "COMPRESSOR": "COMPRESSEUR",
        "HEAT PUMP STATUS": "ETAT POMPE A CHALEUR",
        "AUXILIARY HEATER": "AUXILIARY HEATER",  # contribution appreciated
        "BOOSTER HEATER STAGE 1": "CIRCULATEUR CHAUFF 1",  # contribution appreciated
        "BOOSTER HEATER STAGE 2": "CIRCULATEUR CHAUFF 2",  # contribution appreciated
        "OPERATING MODE": "OPERATING MODE",  # untranslated to French
        "DEFROST": "DEMARRAGE DEGIVRAGE",  # contribution appreciated
    },
    "NEDERLANDS": {  # verified on WPL 25 A / ISG connect; missing keys use English
        "OUTSIDE TEMPERATURE": "BUITENTEMPERATUUR",
        "DHW": "WARM WATER",
        "DHW ACTUAL TEMPERATURE": "ACTUELE TEMPERATUUR",
        "DHW SET TEMPERATURE": "NOMINALE TEMPERATUUR",
        "AMOUNT OF HEAT": "WARMTEHOEVEELHEID",
        "POWER CONSUMPTION": "VERBRUIK",
        "VD HEATING DAY": "VD VERWARMEN DAG",
        "VD DHW DAY": "VD WARM WATER DAG",
        "VD HEATING TOTAL": "VD VERWARMEN TOTAAL",
        "VD DHW TOTAL": "VD WARM WATER TOTAAL",
        "ACTUAL TEMPERATURE HK 1": "ACTUELE TEMPERATUUR HK 1",
        "SET TEMPERATURE HK 1": "GEVRAAGDE TEMP. HK 1",
        "STARTS": "AANT. KEREN STARTEN",
        "COMPRESSOR": "COMPRESSOR",
        "HEAT PUMP STATUS": "STATUS WARMTEPOMP",
    },
    "ITALIANO": "TODO",
    "SVENSKA": "TODO",
    "POLSKI": "TODO",
    "ČEŠTINA": "TODO",
    "MAGYAR": "TODO",
    "ESPAÑOL": "TODO",
    "SUOMI": "TODO",
    "DANSK": "TODO",
}
