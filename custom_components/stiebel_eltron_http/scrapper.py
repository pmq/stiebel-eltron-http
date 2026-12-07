"""Stiebel Eltron ISG scraping client."""

from __future__ import annotations

import re
import socket
from typing import Any

import aiohttp
import async_timeout
import bs4
from homeassistant.const import ATTR_SW_VERSION

from .const import (
    AUXILIARY_HEATER_STATUS_KEY,
    BOOSTER_HEATER_1_STATUS_KEY,
    BOOSTER_HEATER_2_STATUS_KEY,
    COMPRESSOR_STARTS_KEY,
    COMPRESSOR_STATUS_KEY,
    DEFROST_STATUS_KEY,
    DHW_TEMPERATURE_KEY,
    DIAGNOSIS_HEAT_PUMP_STATUS_PATH,
    DIAGNOSIS_SYSTEM_PATH,
    DIAGNOSIS_SYSTEM_STATUS_PATH,
    EXPECTED_HTML_TITLE,
    EXPECTED_TECALOR_HTML_TITLE,
    FIELDS_I18N,
    FLOW_TEMPERATURE_KEY,
    HEATING_KEY,
    HTTP_CONNECTION_TIMEOUT,
    ICON_ON_SRC,
    INFO_HEATPUMP_PATH,
    INFO_SYSTEM_PATH,
    LANGUAGE_DIV_CLASS,
    LOGGER,
    MAC_ADDRESS_KEY,
    OUTSIDE_TEMPERATURE_KEY,
    POWER_CONSUMPTION_DHW_KEY,
    POWER_CONSUMPTION_KEY,
    PROFILE_NETWORK_PATH,
    ROOM_HUMIDITY_KEY,
    ROOM_TEMPERATURE_KEY,
    TARGET_DHW_TEMPERATURE_KEY,
    TARGET_FLOW_TEMPERATURE_KEY,
    TOTAL_HEATING_KEY,
    TOTAL_POWER_CONSUMPTION_DHW_KEY,
    TOTAL_POWER_CONSUMPTION_KEY,
)
from .process_data import (
    DEFAULT_PAGES,
    PAGE_DIAGNOSIS_HEAT_PUMP_STATUS,
    PAGE_DIAGNOSIS_SYSTEM_STATUS,
    PAGE_INFO_HEATPUMP,
    PAGE_INFO_SYSTEM,
    detect_language,
    discover_pages,
    extract_process_values,
    parse_tables,
)


class StiebelEltronScrapingClientError(Exception):
    """Exception to indicate a general scraping error."""

    def __init__(self, message: str) -> None:
        """Initialize with an explanation message."""
        super().__init__(message)


class StiebelEltronScrapingClientCommunicationError(
    StiebelEltronScrapingClientError,
):
    """Exception to indicate a communication error."""


class StiebelEltronScrapingClientAuthenticationError(
    StiebelEltronScrapingClientError,
):
    """Exception to indicate an authentication error."""


def _verify_response_or_raise(response: aiohttp.ClientResponse) -> None:
    """Verify that the response is valid."""
    if response.status in (401, 403):
        msg = "Invalid credentials"
        raise StiebelEltronScrapingClientAuthenticationError(
            msg,
        )
    response.raise_for_status()


MAC_ADDRESS_PATTERN = re.compile(r"\b[0-9a-fA-F]{2}(?:[:-][0-9a-fA-F]{2}){5}\b")
MAC_ADDRESS_PLAIN_PATTERN = re.compile(r"(?i)MAC.{0,40}?\b([0-9a-f]{12})\b")

HTML_LANG_TO_LANGUAGE = {
    "de": "DEUTSCH",
    "en": "ENGLISH",
    "fr": "FRANÇAIS",
    "nl": "NEDERLANDS",
}


def _get_field_i18n(field_key: str, language: str) -> str:
    """Get the internationalized field name for a given key and language."""
    lang_dict = FIELDS_I18N.get(language)
    if isinstance(lang_dict, dict):
        result = lang_dict.get(field_key)
        if result:
            return result

    error_msg = f"Unsupported language for i18n: {language}"
    raise ValueError(error_msg)


def _convert_temperature(value: str) -> float | None:
    """Convert a Stiebel Eltron ISG temperature format (23,3°C) to a float."""
    if isinstance(value, str):
        value = value.replace(",", ".").replace("°C", "").strip()
    try:
        return float(value)
    except ValueError:
        return None


def _convert_percentage(value: str) -> float | None:
    """Convert a Stiebel Eltron ISG temperature format (53,3%) to a float."""
    if isinstance(value, str):
        value = value.replace(",", ".").replace("%", "").strip()
    try:
        return float(value)
    except ValueError:
        return None


def _convert_number(value: str) -> float | None:
    """Convert a Stiebel Eltron ISG number to a float."""
    if isinstance(value, str):
        value = value.replace(",", ".").strip()
    try:
        return float(value)
    except ValueError:
        return None


def _convert_energy(value: str) -> float | None:
    """Convert a Stiebel Eltron ISG energy format (24,249MWh) to a float in KWh."""
    # WPM4 shows "KWh", WPM 3i shows "kWh"
    upper_value = value.upper()
    is_mwh = "MWH" in upper_value
    is_kwh = "KWH" in upper_value
    if not (is_kwh or is_mwh):
        return None  # not a valid energy value

    clean_value = upper_value.replace(",", ".").replace("MWH", "").replace("KWH", "")
    clean_value = clean_value.strip()
    try:
        result = float(clean_value)
        if is_mwh:
            result *= 1000  # Convert MWh to kWh

    except ValueError:
        return None
    else:
        return result


class StiebelEltronScrapingClient:
    """Scrape data from the Stiebel Eltron ISG web portal."""

    def __init__(
        self,
        host: str,
        session: aiohttp.ClientSession,
    ) -> None:
        """Stiebel Eltron scraping client."""
        self._host = host
        self._session = session
        self._pages: dict[str, str] | None = None
        # kept for diagnostics
        self.language: str | None = None
        self.last_tables: dict[str, Any] = {}

    async def async_test_connect(self) -> Any:
        """Test that we can connect."""
        url = f"http://{self._host}/"

        try:
            response = await self._api_wrapper(
                method="GET",
                url=url,
            )
            self._check_title(response)
            language = self._extract_language_from_page_content(response)
            LOGGER.debug(
                "Connection test to %s successful, found language '%s'",
                self._host,
                language,
            )

        except aiohttp.ClientResponseError as exception:
            msg = f"Failed to connect to {self._host} - {exception}"
            raise StiebelEltronScrapingClientError(
                msg,
            ) from exception
        else:
            return response

    async def async_get_device_info(self) -> Any:
        """Retrieve device info from the ISG device."""
        result = {}

        result.update(await self.async_get_mac_address())
        result.update(await self.async_get_versions())

        return result

    async def async_get_mac_address(self) -> Any:
        """Retrieve the MAC address from the ISG device."""
        return await self.async_scrape_profile_network()

    async def async_get_versions(self) -> Any:
        """Retrieve the hardware and software versions from the ISG device."""
        return await self.async_scrape_diagnosis_system()

    async def async_discover_pages(self) -> dict[str, str]:
        """
        Read the navigation menu to find the page ids of this controller.

        Menu ids differ between controller generations (WPM4 vs. WPM 3i), see
        :func:`discover_pages`. Falls back to the WPM4 defaults on errors.
        """
        try:
            response = await self._api_wrapper(
                method="GET",
                url=f"http://{self._host}{INFO_SYSTEM_PATH}",
            )
            self._pages = discover_pages(response)
        except StiebelEltronScrapingClientAuthenticationError:
            raise
        except StiebelEltronScrapingClientError as exception:
            LOGGER.warning(
                "Could not read ISG menu, using default page ids: %s", exception
            )
            self._pages = dict(DEFAULT_PAGES)

        LOGGER.debug("Using ISG pages: %s", self._pages)
        return self._pages

    @property
    def pages(self) -> dict[str, str] | None:
        """Return the page ids in use (after the first fetch)."""
        return self._pages

    async def async_fetch_all(self) -> Any:
        """
        Scrape all available data from the ISG web portal.

        Every page is fetched once. A page that fails to load or parse only
        drops its own values; the update fails only if no page could be read.
        """
        if self._pages is None:
            await self.async_discover_pages()
        pages = self._pages or DEFAULT_PAGES

        responses: dict[str, str] = {}
        errors: list[str] = []
        for page, path in pages.items():
            try:
                responses[page] = await self._api_wrapper(
                    method="GET",
                    url=f"http://{self._host}{path}",
                )
            except StiebelEltronScrapingClientAuthenticationError:
                raise
            except StiebelEltronScrapingClientError as exception:
                errors.append(f"{page} ({path}): {exception}")

        if not responses:
            msg = "No ISG page could be read: " + "; ".join(errors)
            raise StiebelEltronScrapingClientCommunicationError(msg)
        if errors:
            LOGGER.debug("Some ISG pages could not be read: %s", errors)

        result: dict[str, Any] = {}
        extractors = {
            PAGE_INFO_SYSTEM: self._extract_info_system,
            PAGE_INFO_HEATPUMP: self._extract_info_heatpump,
            PAGE_DIAGNOSIS_HEAT_PUMP_STATUS: self._extract_diagnosis_heat_pump_status,
            PAGE_DIAGNOSIS_SYSTEM_STATUS: self._extract_diagnosis_system_status,
        }
        for page, extractor in extractors.items():
            if page not in responses:
                continue
            try:
                result.update(extractor(responses[page]))
            except Exception:  # noqa: BLE001 - one odd page must not break all
                LOGGER.warning("Could not parse ISG page %s", page, exc_info=True)

        tables = {}
        for page, response in responses.items():
            try:
                tables[page] = parse_tables(response)
            except Exception:  # noqa: BLE001
                LOGGER.warning("Could not parse ISG page %s", page, exc_info=True)
        first_page = responses.get(PAGE_INFO_SYSTEM) or next(iter(responses.values()))
        self.language = detect_language(first_page)
        self.last_tables = tables
        result.update(extract_process_values(tables, self.language))

        LOGGER.debug("Scraped data: %s", result)
        return result

    async def async_scrape_info_system(self) -> Any:
        """Scrape data from the Info / System page."""
        url = f"http://{self._host}{INFO_SYSTEM_PATH}"

        try:
            response = await self._api_wrapper(
                method="GET",
                url=url,
            )
            result = self._extract_info_system(response)

        except aiohttp.ClientResponseError as exception:
            msg = f"Failed to connect to {self._host} - {exception}"
            raise StiebelEltronScrapingClientError(
                msg,
            ) from exception
        else:
            return result

    async def async_scrape_info_heatpump(self) -> Any:
        """Scrape data from the Info / Heat Pump page."""
        url = f"http://{self._host}{INFO_HEATPUMP_PATH}"

        try:
            response = await self._api_wrapper(
                method="GET",
                url=url,
            )
            result = self._extract_info_heatpump(response)

        except aiohttp.ClientResponseError as exception:
            msg = f"Failed to connect to {self._host} - {exception}"
            raise StiebelEltronScrapingClientError(
                msg,
            ) from exception
        else:
            return result

    async def async_scrape_diagnosis_system_status(self) -> Any:
        """Scrape data from the Diagnosis / System Status page."""
        url = f"http://{self._host}{DIAGNOSIS_SYSTEM_STATUS_PATH}"

        try:
            response = await self._api_wrapper(
                method="GET",
                url=url,
            )
            result = self._extract_diagnosis_system_status(response)

        except aiohttp.ClientResponseError as exception:
            msg = f"Failed to connect to {self._host} - {exception}"
            raise StiebelEltronScrapingClientError(
                msg,
            ) from exception
        else:
            return result

    async def async_scrape_diagnosis_heat_pump_status(self) -> Any:
        """Scrape data from the Diagnosis / Heat Pump Status page."""
        url = f"http://{self._host}{DIAGNOSIS_HEAT_PUMP_STATUS_PATH}"

        try:
            response = await self._api_wrapper(
                method="GET",
                url=url,
            )
            result = self._extract_diagnosis_heat_pump_status(response)

        except aiohttp.ClientResponseError as exception:
            msg = f"Failed to connect to {self._host} - {exception}"
            raise StiebelEltronScrapingClientError(
                msg,
            ) from exception
        else:
            return result

    async def async_scrape_diagnosis_system(self) -> Any:
        """Scrape data from the Diagnosis / System page."""
        url = f"http://{self._host}{DIAGNOSIS_SYSTEM_PATH}"

        try:
            response = await self._api_wrapper(
                method="GET",
                url=url,
            )
            result = self._extract_diagnosis_system(response)

        except aiohttp.ClientResponseError as exception:
            msg = f"Failed to connect to {self._host} - {exception}"
            raise StiebelEltronScrapingClientError(
                msg,
            ) from exception
        else:
            return result

    async def async_scrape_profile_network(self) -> Any:
        """Scrape data from the Profile / Network page."""
        url = f"http://{self._host}{PROFILE_NETWORK_PATH}"

        try:
            response = await self._api_wrapper(
                method="GET",
                url=url,
            )
            result = self._extract_profile_network(response)

        except aiohttp.ClientResponseError as exception:
            msg = f"Failed to connect to {self._host} - {exception}"
            raise StiebelEltronScrapingClientError(
                msg,
            ) from exception
        else:
            return result

    def _check_title(self, response: str) -> None:
        """Check if the title matches the expected."""
        soup = bs4.BeautifulSoup(response, "html.parser")
        title = soup.title.string if soup.title and soup.title.string else None
        LOGGER.debug(
            "Potential ISG replied with an HTML doc containing title: %s", title
        )
        if not title:
            error_msg = "No title found, this does not look like an ISG device"
            raise StiebelEltronScrapingClientError(error_msg)
        if not (EXPECTED_HTML_TITLE in title or EXPECTED_TECALOR_HTML_TITLE in title):
            raise StiebelEltronScrapingClientError(title)

    def _extract_language_from_page_content(self, page_content: str) -> str:
        """Extract the language from the HTML response."""
        soup = bs4.BeautifulSoup(page_content, "html.parser")
        return self._extract_language(soup)

    def _extract_language(self, soup: bs4.BeautifulSoup) -> str:
        """Extract the language from the HTML response."""
        lang_divs = soup.find_all("div", class_=LANGUAGE_DIV_CLASS)

        if not lang_divs or not lang_divs[0].get_text(strip=True):
            # Older firmware (e.g. v4.0.0) has no language selector, but sets
            # the language on the <html> element (issue #70)
            html = soup.find("html")
            lang_attr = str(html.get("lang", "")) if html else ""
            language = HTML_LANG_TO_LANGUAGE.get(lang_attr[:2].lower())
            if language:
                LOGGER.debug("No language div found, using html lang %s", lang_attr)
                return language
            LOGGER.warning(
                "No language div found, defaulting to English",
            )
            # try English as default
            return "ENGLISH"

        if len(lang_divs) > 1:
            LOGGER.warning(
                "Multiple language divs found, using the first one: %s",
                lang_divs,
            )

        return lang_divs[0].get_text(strip=True)

    def _extract_energy(
        self, table: bs4.element.Tag, expected_header: str
    ) -> float | None:
        table_rows = table.find_all("tr")
        for curr_table_row in table_rows:
            curr_table_elems = curr_table_row.find_all(["td", "th"])  # type: ignore  # noqa: PGH003

            if not curr_table_elems:
                continue
            curr_table_elems = [elem.get_text(strip=True) for elem in curr_table_elems]

            if len(curr_table_elems) < 2:  # noqa: PLR2004
                continue

            if curr_table_elems[0] == expected_header:
                return _convert_energy(curr_table_elems[1])

        return None  # not found

    def _extract_number(
        self, table: bs4.element.Tag, expected_header: str
    ) -> float | None:
        table_rows = table.find_all("tr")
        for curr_table_row in table_rows:
            curr_table_elems = curr_table_row.find_all(["td", "th"])  # type: ignore  # noqa: PGH003

            if not curr_table_elems:
                continue
            curr_table_elems = [elem.get_text(strip=True) for elem in curr_table_elems]

            if len(curr_table_elems) < 2:  # noqa: PLR2004
                continue

            if curr_table_elems[0] == expected_header:
                return _convert_number(curr_table_elems[1])

        return None  # not found

    def _extract_temperature(
        self, table: bs4.element.Tag, expected_header: str
    ) -> float | None:
        """Extract a temperature from a row in the given table."""
        table_rows = table.find_all("tr")
        for curr_table_row in table_rows:
            if curr_table_row.find_parent("table") is not table:
                continue

            curr_table_elems = curr_table_row.find_all(["td", "th"], recursive=False)  # type: ignore  # noqa: PGH003

            if len(curr_table_elems) < 2:  # noqa: PLR2004
                continue

            if curr_table_elems[0].get_text(strip=True) == expected_header:
                return _convert_temperature(curr_table_elems[1].get_text(strip=True))

        return None

    def _find_table(
        self, soup: bs4.BeautifulSoup, expected_header: str
    ) -> bs4.element.Tag | None:
        """Find a table by its first heading without assuming a fixed layout."""
        for header in soup.find_all("th"):
            if header.get_text(strip=True) != expected_header:
                continue

            table = header.find_parent("table")
            if isinstance(table, bs4.element.Tag) and table.find("th") is header:
                return table

        return None

    def _extract_boolean(self, table: bs4.element.Tag, expected_header: str) -> bool:
        """
        Extract a boolean flag from the given table.

        Returns True if the 'on' icon is detected for the given header.
        Returns False if another icon is detected or the header is missing
        altogether.
        """
        table_rows = table.find_all("tr")
        for curr_table_row in table_rows:
            curr_table_elems = curr_table_row.find_all(["td", "th"])  # type: ignore  # noqa: PGH003

            if not curr_table_elems or len(curr_table_elems) < 2:  # noqa: PLR2004
                continue

            if curr_table_elems[0].get_text(strip=True) != expected_header:
                continue

            icon = curr_table_elems[1].find("img")  # pyright: ignore[reportAttributeAccessIssue]
            if not icon:
                continue

            icon_src = icon.get("src")  # pyright: ignore[reportAttributeAccessIssue]
            if not icon_src:
                continue

            return ICON_ON_SRC in icon_src
        return False

    def _extract_version(self, table: bs4.element.Tag, language: str) -> float | str:
        major_version, minor_version, revision = None, None, None

        table_rows = table.find_all("tr")
        for curr_table_row in table_rows:
            curr_table_elems = curr_table_row.find_all(["td", "th"])  # type: ignore  # noqa: PGH003

            if not curr_table_elems:
                continue
            curr_table_elems = [elem.get_text(strip=True) for elem in curr_table_elems]

            if len(curr_table_elems) < 2:  # noqa: PLR2004
                continue

            if curr_table_elems[0] == _get_field_i18n("MAJOR_VERSION", language):
                major_version = curr_table_elems[1]
            elif curr_table_elems[0] == _get_field_i18n("MINOR_VERSION", language):
                minor_version = curr_table_elems[1]
            elif curr_table_elems[0] == _get_field_i18n("REVISION", language):
                revision = curr_table_elems[1]

        return f"{major_version}.{minor_version}.{revision}"

    def _extract_info_system(self, response: str) -> dict:
        """Extract the interesting values from the Info > System page."""
        soup = bs4.BeautifulSoup(response, "html.parser")
        result = {}

        # determine language
        language = self._extract_language(soup)
        LOGGER.debug("Detected language on Info > System page: %s", language)

        dhw_table = self._find_table(soup, _get_field_i18n("DHW", language))
        if dhw_table:
            result[DHW_TEMPERATURE_KEY] = self._extract_temperature(
                dhw_table,
                _get_field_i18n("DHW ACTUAL TEMPERATURE", language),
            )
            result[TARGET_DHW_TEMPERATURE_KEY] = self._extract_temperature(
                dhw_table,
                _get_field_i18n("DHW SET TEMPERATURE", language),
            )

        for curr_row in soup.find_all("tr"):
            curr_row_elems = curr_row.find_all(["td", "th"])  # type: ignore  # noqa: PGH003

            if not curr_row_elems:
                continue

            curr_row_elems = [elem.get_text(strip=True) for elem in curr_row_elems]

            # find the requested data
            if curr_row_elems[0] == _get_field_i18n("ACTUAL TEMPERATURE 1", language):
                result[ROOM_TEMPERATURE_KEY] = _convert_temperature(curr_row_elems[1])
            elif curr_row_elems[0] == _get_field_i18n("OUTSIDE TEMPERATURE", language):
                result[OUTSIDE_TEMPERATURE_KEY] = _convert_temperature(
                    curr_row_elems[1]
                )
            elif curr_row_elems[0] == _get_field_i18n("RELATIVE HUMIDITY 1", language):
                result[ROOM_HUMIDITY_KEY] = _convert_percentage(curr_row_elems[1])
            elif curr_row_elems[0] == _get_field_i18n(
                "ACTUAL TEMPERATURE HK 1", language
            ):
                result[FLOW_TEMPERATURE_KEY] = _convert_temperature(curr_row_elems[1])
            elif curr_row_elems[0] == _get_field_i18n("SET TEMPERATURE HK 1", language):
                result[TARGET_FLOW_TEMPERATURE_KEY] = _convert_temperature(
                    curr_row_elems[1]
                )

        # return the scraped data
        LOGGER.debug("Extracted data from Info > System page: %s", result)
        return result

    def _extract_info_heatpump(self, response: str) -> dict:
        """Extract the interesting values from the Info > Heat Pump page."""
        soup = bs4.BeautifulSoup(response, "html.parser")
        result = {}

        # determine language
        language = self._extract_language(soup)
        LOGGER.debug("Detected language on Info > Heat Pump page: %s", language)

        # find all tables
        all_tables = soup.find_all("table")

        for curr_table in all_tables:
            all_rows = curr_table.find_all("tr")  # type: ignore  # noqa: PGH003
            if not all_rows:
                continue
            all_headers = all_rows[0].find_all(["th"])  # type: ignore  # noqa: PGH003

            curr_headers = [header.get_text(strip=True) for header in all_headers]
            if not curr_headers:
                continue  # e.g. layout tables or empty status tables

            if curr_headers[0] == _get_field_i18n("AMOUNT OF HEAT", language):
                result[HEATING_KEY] = self._extract_energy(
                    curr_table,  # type: ignore  # noqa: PGH003
                    _get_field_i18n("VD HEATING DAY", language),
                )
                result[TOTAL_HEATING_KEY] = self._extract_energy(
                    curr_table,  # type: ignore  # noqa: PGH003
                    _get_field_i18n("VD HEATING TOTAL", language),
                )
            elif curr_headers[0] == _get_field_i18n("POWER CONSUMPTION", language):
                result[POWER_CONSUMPTION_KEY] = self._extract_energy(
                    curr_table,  # type: ignore  # noqa: PGH003
                    _get_field_i18n("VD HEATING DAY", language),
                )
                result[POWER_CONSUMPTION_DHW_KEY] = self._extract_energy(
                    curr_table,  # type: ignore  # noqa: PGH003
                    _get_field_i18n("VD DHW DAY", language),
                )
                result[TOTAL_POWER_CONSUMPTION_KEY] = self._extract_energy(
                    curr_table,  # type: ignore  # noqa: PGH003
                    _get_field_i18n("VD HEATING TOTAL", language),
                )
                result[TOTAL_POWER_CONSUMPTION_DHW_KEY] = self._extract_energy(
                    curr_table,  # type: ignore  # noqa: PGH003
                    _get_field_i18n("VD DHW TOTAL", language),
                )
            elif curr_headers[0] == _get_field_i18n("STARTS", language):
                result[COMPRESSOR_STARTS_KEY] = self._extract_number(
                    curr_table,  # type: ignore  # noqa: PGH003
                    _get_field_i18n("COMPRESSOR", language),
                )

        # return the scraped data
        LOGGER.debug("Extracted data from Info > Heat Pump page: %s", result)
        return result

    def _extract_diagnosis_system_status(self, response: str) -> dict:
        """Extract the interesting values from the Diagnosis > System Status page."""
        soup = bs4.BeautifulSoup(response, "html.parser")

        # initialize value as 'off'
        result = {
            DEFROST_STATUS_KEY: False,
        }

        # determine language
        language = self._extract_language(soup)
        LOGGER.debug(
            "Detected language on Diagnosis > System Status page: %s", language
        )

        # find all tables
        all_tables = soup.find_all("table")

        for curr_table in all_tables:
            all_rows = curr_table.find_all("tr")  # type: ignore  # noqa: PGH003
            if not all_rows:
                continue
            all_headers = all_rows[0].find_all(["th"])  # type: ignore  # noqa: PGH003

            curr_headers = [header.get_text(strip=True) for header in all_headers]
            if not curr_headers:
                continue  # e.g. layout tables or empty status tables

            if curr_headers[0] == _get_field_i18n("OPERATING MODE", language):
                result[DEFROST_STATUS_KEY] = self._extract_boolean(
                    curr_table,  # type: ignore  # noqa: PGH003
                    _get_field_i18n("DEFROST", language),
                )

        # return the scraped data
        LOGGER.debug("Extracted data from Diagnosis > System Status page: %s", result)
        return result

    def _extract_diagnosis_heat_pump_status(self, response: str) -> dict:
        """Extract the interesting values from the Diagnosis > Heat Pump Status page."""
        soup = bs4.BeautifulSoup(response, "html.parser")

        # initialize all values as 'off'
        result = {
            AUXILIARY_HEATER_STATUS_KEY: False,
            BOOSTER_HEATER_1_STATUS_KEY: False,
            BOOSTER_HEATER_2_STATUS_KEY: False,
            COMPRESSOR_STATUS_KEY: False,
        }

        # determine language
        language = self._extract_language(soup)
        LOGGER.debug(
            "Detected language on Diagnosis > Heat Pump Status page: %s", language
        )

        # find all tables
        all_tables = soup.find_all("table")

        for curr_table in all_tables:
            all_rows = curr_table.find_all("tr")  # type: ignore  # noqa: PGH003
            if not all_rows:
                continue
            all_headers = all_rows[0].find_all(["th"])  # type: ignore  # noqa: PGH003

            curr_headers = [header.get_text(strip=True) for header in all_headers]
            if not curr_headers:
                continue  # e.g. layout tables or empty status tables

            if curr_headers[0] == _get_field_i18n("HEAT PUMP STATUS", language):
                result[COMPRESSOR_STATUS_KEY] = self._extract_boolean(
                    curr_table,  # type: ignore  # noqa: PGH003
                    _get_field_i18n("COMPRESSOR", language),
                )
                result[AUXILIARY_HEATER_STATUS_KEY] = self._extract_boolean(
                    curr_table,  # type: ignore  # noqa: PGH003
                    _get_field_i18n("AUXILIARY HEATER", language),
                )
                result[BOOSTER_HEATER_1_STATUS_KEY] = self._extract_boolean(
                    curr_table,  # type: ignore  # noqa: PGH003
                    _get_field_i18n("BOOSTER HEATER STAGE 1", language),
                )
                result[BOOSTER_HEATER_2_STATUS_KEY] = self._extract_boolean(
                    curr_table,  # type: ignore  # noqa: PGH003
                    _get_field_i18n("BOOSTER HEATER STAGE 2", language),
                )

        # return the scraped data
        LOGGER.debug(
            "Extracted data from Diagnosis > Heat Pump Status page: %s", result
        )
        return result

    def _extract_diagnosis_system(self, response: str) -> dict:
        """Extract the interesting values from the Diagnosis > System page."""
        soup = bs4.BeautifulSoup(response, "html.parser")
        result = {}

        # determine language
        language = self._extract_language(soup)
        LOGGER.debug("Detected language on Diagnosis > System page: %s", language)

        # find all tables
        all_tables = soup.find_all("table")

        for curr_table in all_tables:
            all_rows = curr_table.find_all("tr")  # type: ignore  # noqa: PGH003
            if not all_rows:
                continue
            all_headers = all_rows[0].find_all(["th"])  # type: ignore  # noqa: PGH003

            curr_headers = [header.get_text(strip=True) for header in all_headers]
            if not curr_headers:
                continue  # e.g. layout tables or empty status tables
            match curr_headers[0]:
                case "ISG":
                    result[ATTR_SW_VERSION] = self._extract_version(
                        curr_table,  # type: ignore  # noqa: PGH003
                        language,
                    )

        # return the scraped data
        LOGGER.debug("Extracted data from Diagnosis > System page: %s", result)
        return result

    def _extract_profile_network(self, response: str) -> dict:
        """Extract the interesting values from the Profile > Network page."""
        soup = bs4.BeautifulSoup(response, "html.parser")
        result = {}

        # ISG connect pages carry a hidden, per-request session token of hex
        # digits; it must not be mistaken for the MAC address (unstable
        # unique_id). Drop hidden elements and only accept separated MACs.
        for hidden in soup.select('[style*="display:none"], [style*="display: none"]'):
            hidden.decompose()
        for token in soup.select("#sessionToken, .sessionToken"):
            token.decompose()
        full_text = soup.get_text(" ")

        found_mac_addresses = MAC_ADDRESS_PATTERN.findall(full_text)
        if not found_mac_addresses:
            # older firmware may print the MAC without separators
            found_mac_addresses = MAC_ADDRESS_PLAIN_PATTERN.findall(full_text)
        if found_mac_addresses:
            result[MAC_ADDRESS_KEY] = found_mac_addresses[0]
        else:
            LOGGER.error("No MAC address found on Profile > Network page")

        # return the scraped data
        LOGGER.debug("Extracted data from Profile > Network page: %s", result)
        return result

    async def _api_wrapper(
        self,
        method: str,
        url: str,
        data: dict | None = None,
    ) -> Any:
        """Get information from the API."""
        try:
            headers = {"User-Agent": "StiebelEltronScrapingClient/1.0"}

            async with async_timeout.timeout(HTTP_CONNECTION_TIMEOUT):
                response = await self._session.request(
                    method=method,
                    url=url,
                    headers=headers,
                    json=data,
                )
                _verify_response_or_raise(response)
                return await response.text(encoding="utf-8", errors="replace")

        except TimeoutError as exception:
            msg = f"Timeout error fetching information - {exception}"
            raise StiebelEltronScrapingClientCommunicationError(
                msg,
            ) from exception

        except (aiohttp.ClientError, socket.gaierror) as exception:
            msg = f"Error fetching information - {exception}"
            raise StiebelEltronScrapingClientCommunicationError(
                msg,
            ) from exception

        except Exception as exception:  # pylint: disable=broad-except
            msg = f"Something really wrong happened! - {exception}"
            raise StiebelEltronScrapingClientError(
                msg,
            ) from exception
