"""Diagnostics support for Stiebel Eltron ISG without Modbus."""

from __future__ import annotations

import re
from typing import TYPE_CHECKING, Any

from homeassistant.components.diagnostics import async_redact_data
from homeassistant.const import CONF_HOST, CONF_PASSWORD, CONF_USERNAME

from .const import MAC_ADDRESS_KEY
from .isg_labels import SUPPORTED_LANGUAGES
from .isg_values import unknown_labels

if TYPE_CHECKING:
    from homeassistant.core import HomeAssistant

    from .data import StiebelEltronHttpConfigEntry

# The manufacturer can identify an installation by its MAC address, serial
# number or heat pump id (Diagnosis > System), so those never leave Home
# Assistant, wherever they appear.
TO_REDACT = {
    CONF_HOST,
    CONF_PASSWORD,
    CONF_USERNAME,
    MAC_ADDRESS_KEY,
    "serial",
    "serial_number",
    "unique_id",
    "HP-ID",
}
_MAC_RE = re.compile(r"\b(?:[0-9A-Fa-f]{2}[:-]){5}[0-9A-Fa-f]{2}\b")
# Word stems of "serial number" in the twelve ISG languages: SERIE in German,
# Dutch, Swedish, Danish, Italian and Spanish, SERIAL in English, SÉRIE in
# French, SERYJ in Polish, SÉRIOV in Czech, SOROZAT in Hungarian and SARJA in
# Finnish. A row whose label contains one is dropped, whatever the page.
_SERIAL_LABEL_RE = re.compile(
    r"SERIE|SERIAL|SÉRIE|SERYJ|SÉRIOV|SOROZAT|SARJA", re.IGNORECASE
)
REDACTED = "**REDACTED**"


def _scrub(value: Any) -> Any:
    """Remove MAC addresses and serial-number rows from any nested value."""
    if isinstance(value, dict):
        return {
            key: REDACTED
            if isinstance(key, str)
            and (_SERIAL_LABEL_RE.search(key) or key in TO_REDACT)
            else _scrub(item)
            for key, item in value.items()
        }
    if isinstance(value, list | tuple):
        return [_scrub(item) for item in value]
    if isinstance(value, str):
        return _MAC_RE.sub(REDACTED, value)
    return value


async def async_get_config_entry_diagnostics(
    hass: HomeAssistant,  # noqa: ARG001
    entry: StiebelEltronHttpConfigEntry,
) -> dict[str, Any]:
    """
    Return diagnostics for a config entry.

    Contains the raw tables of every ISG page read, so that users can share
    the layout of their model and the labels of their ISG language.
    """
    runtime = entry.runtime_data
    client = runtime.client
    tables = client.last_tables
    return _scrub(
        {
            "entry": async_redact_data(dict(entry.data), TO_REDACT),
            "device": async_redact_data(runtime.coordinator.device_data, TO_REDACT),
            "isg_language": client.language,
            "isg_language_supported": client.language in SUPPORTED_LANGUAGES,
            "pages": client.pages,
            "unknown_labels": unknown_labels(tables),
            "tables": tables,
            "data": runtime.coordinator.data,
        }
    )
