"""Identifying web values never leave Home Assistant in the diagnostics."""

# This project uses unittest discovery.
# ruff: noqa: PT009

from unittest import TestCase

from custom_components.stiebel_eltron_http.diagnostics import REDACTED, _scrub

LABELS = (
    "HP-ID",
    "SERIENNUMMER",
    "SERIAL NUMBER",
    "NUMÉRO DE SÉRIE",
    "NUMERO DI SERIE",
    "NUMER SERYJNY",
    "SÉRIOVÉ ČÍSLO",
    "SOROZATSZÁM",
    "SARJANUMERO",
)


class DiagnosticsScrubTests(TestCase):
    """Heat pump id, serial numbers and MAC addresses are removed."""

    def test_identifying_rows_are_redacted(self) -> None:
        """Heat pump id and serial-number rows are removed from the web tables."""
        for label in LABELS:
            with self.subTest(label=label):
                tables = {
                    "diagnosis_system": {"WÄRMEPUMPE": {label: "12345", "WP-TYP": "X"}}
                }
                rows = _scrub(tables)["diagnosis_system"]["WÄRMEPUMPE"]
                self.assertEqual(rows[label], REDACTED)
                self.assertEqual(rows["WP-TYP"], "X")

    def test_mac_addresses_are_redacted_anywhere(self) -> None:
        """A MAC address inside any text is replaced."""
        self.assertEqual(_scrub(["ISG 00:1A:2B:3C:4D:5E"]), [f"ISG {REDACTED}"])
