# Stiebel Eltron heat pump integration as Home Assistant sensors
## What it does
Stiebel Eltron HTTP is a Home Assistant integration that connects and scrapes your local Stiebel Eltron ISG webserver to retrieve data from your heat pump system, as HA sensors. See below the provided sensors.

It is not meant to be a climate entity and thus cannot set the temperatures, change the modes, etc. See the official HA integration for that (but know that you'll need to find a way to activate Modbus on your ISG, which might or might not be possible).

This integration is designed to work out-of-the-box and auto-discover your Stiebel Eltron ISG device.

It has also been reported to work with some Tecalor-branded ISG devices, like WPF13.

## Prerequisites
- A [Stiebel Eltron heat pump](https://www.stiebel-eltron.com/en/home/products-solutions/renewables/heat_pump.html)
- A [Stiebel Eltron Internet Service Gateway (ISG)](https://www.stiebel-eltron.com/en/home/products-solutions/renewables/controller_energymanagement/isg-web/isg-web.html), connected to your heat pump and your network


## Installation
<details><summary><b>Using the Marketplace (formerly HACS)</b></summary>

1. Open the **Marketplace** in Home Assistant (before Home Assistant 2026.11: the [HACS](https://hacs.xyz/) section)
2. Search and install **Stiebel Eltron**
3. After a few moments, your Stiebel Eltron ISG should be auto-detected, and you can set it up in **Settings / Devices & Services**
4. Otherwise, set it up manually from the same menu, using your ISG IP address. With several ISGs, give each a name (e.g. its site): it is used for the device and the entity IDs

</details>
<details><summary><b>Manually</b></summary>

1. Download this repository;
2. Copy the directory **custom_components/stiebel_eltron_http** to your Home Assistant **config/custom_components/stiebel_eltron_http**
3. Restart HomeAssistant
4. After a few moments, your Stiebel Eltron ISG should be auto-detected, and you can set it up in **Settings / Devices & Services**
5. Otherwise, set it up manually from the same menu, using your ISG IP address

</details>


## Provided sensors

- Room temperature
- Room relative humidity
- Outside temperature
- Flow temperature
- Target flow temperature
- Domestic hot water temperature
- Target domestic hot water temperature
- Heating produced (daily reset, correctly handled by HA)
- Total heating produced (ever)
- Energy consumption (daily reset, correctly handled by HA)
- Energy consumption for Domestic Hot Water (daily reset, correctly handled by HA)
- Total energy consumption (ever)
- Total energy consumption for Domestic Hot Water (ever)
- Compressor starts

Binary sensors (on/off):
- Compressor
- Auxiliary heater
- Booster heater stages 1 and 2
- Defrost

> **Upgrading from 1.7.0 or older:** these on/off states used to be sensor
> entities. They are binary sensors now (`binary_sensor.*`); the old
> `sensor.*` entities are removed on upgrade, so update automations and
> dashboards that use them.

Like all values, a sensor is only created once the ISG has shown it, so a
heat pump without room sensor or hot water gets no such entities. Status
items are listed only while they are on; compressor, heating mode, heating
circuit pump and fault are created from the start, DHW (Domestic Hot Water) mode if the system
shows a DHW temperature and defrost if it counts defrosts, each where its
label is known in the language of the ISG. Other status items appear the
first time they are on.

With the **Energy consumption** sensor, you can add this precious data to your Energy dashboard, to monitor the individual consumption by your heat pump. See below for example screenshots.

If you also use your system for DHW (Domestic Hot Water), you can also use the **Energy consumption DHW** sensor to monitor also the energy spent specifically for this purpose.


### Process data sensors (model dependent)

In addition, the integration reads the process data the ISG shows on its
INFO and DIAGNOSIS pages, e.g. compressor speed (target/actual), heat source
flow/return temperature and pump power, refrigerant pressures and
temperatures, inverter values, runtimes and defrost counters.

Which values exist depends on the heat pump model, the controller (WPM4,
WPM 3i, ...) and the current operating state. An entity is created once its
value has been shown by the ISG; while the ISG hides the row (component off
or not present), the entity reports *unknown*. Expert values from
*Heat pump analysis* are diagnostic entities and disabled by default.

Further values: the energy balance (heat, power consumption and efficiency
of the last 24 h, 12 months and the 12 months before; ISG web), the status
items (heating, DHW, defrost, pumps, valves, inverter power supply, oil sump
heater, fault) and an
*Active status* sensor listing every item the status pages show (e.g. summer
mode or utility lock), SG Ready and its inputs, the CAN bus state and the
latest entry of the message list with its date and, on German ISG pages,
the text of the message number (`isg_messages.py`). Versions, energy balance and message list are read every 10 minutes.

After a power cut the ISG fills its pages step by step while the heat pump
manager boots; values come back one after another within a few minutes. The
device page shows the ISG software as *Firmware* and the software of heat
pump manager, heat pump, FES and FET as *Hardware* (e.g.
`WPM 449.11 · WP 445.3 · FES 502.6 · FET 501.3`); an update shows there
within 10 minutes.

### ISG languages

The ISG web interface is read in all twelve languages the ISG offers:
German, English, Dutch, French, Italian, Swedish, Polish, Czech, Hungarian,
Spanish, Finnish and Danish. The labels in `isg_labels.py` were read from
real ISGs by switching them through every language: a WPE-I brine heat pump,
a WPL-A air source heat pump and a WPL 25 A with intermediate injection (all
WPM4) and a WPF brine heat pump on a WPM 3i, the login page included. A test
reads every value of the recorded pages at its German row in each language.

Entity names follow the wording of the ISG web interface and are translated
into English, German, Dutch, French, Italian and Czech; in other Home
Assistant languages they are shown in English. If your ISG shows a label the
integration does not know (e.g. after a firmware update), download the
diagnostics of the device: the section `unknown_labels` lists the labels to
add. Contributions welcome.

### Adding a heat pump model or language

Tested on WPE-I, WPF, WPL-A and WPL 25 A heat pumps with WPM4 and WPM 3i.
Other models (e.g. the LWZ ventilation units) show other or additional rows.
To get them supported, open an issue with the template *New heat pump model
or ISG language* and attach the diagnostics download of your ISG. It
contains the tables the integration read and the labels it did not
recognise, with MAC address, serial number and heat pump id removed. If a whole page is
missing (e.g. ventilation), copy its value tables from the ISG into the
issue; please never share the pages *Profile > Network* or *Diagnosis >
System* unredacted.

## Screenshots
![All sensors](./screenshots/device.png)
![Individual tracking](./screenshots/individual-device-tracking.png)
