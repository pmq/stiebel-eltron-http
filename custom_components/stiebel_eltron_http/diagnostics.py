"""Diagnostics support for Stiebel Eltron ISG without Modbus."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from homeassistant.components.diagnostics import async_redact_data
from homeassistant.const import CONF_HOST

from .const import MAC_ADDRESS_KEY
from .isg_labels import SUPPORTED_LANGUAGES
from .process_data import unknown_labels

if TYPE_CHECKING:
    from homeassistant.core import HomeAssistant

    from .data import StiebelEltronHttpConfigEntry

TO_REDACT = {CONF_HOST, MAC_ADDRESS_KEY}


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
    return {
        "entry": async_redact_data(dict(entry.data), TO_REDACT),
        "device": async_redact_data(
            getattr(runtime.coordinator, "device_data", {}) or {}, TO_REDACT
        ),
        "isg_language": client.language,
        "isg_language_supported": client.language in SUPPORTED_LANGUAGES,
        "pages": client.pages,
        "unknown_labels": unknown_labels(tables),
        "tables": tables,
        "data": runtime.coordinator.data,
    }
