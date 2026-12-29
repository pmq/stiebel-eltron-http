"""Config flow for the Stiebel Eltron ISG without Modbus integration."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any
from urllib.parse import urlsplit

import aiohttp
import voluptuous as vol
from homeassistant.config_entries import ConfigFlow, ConfigFlowResult
from homeassistant.const import CONF_HOST, CONF_NAME, CONF_PASSWORD, CONF_USERNAME
from homeassistant.helpers.aiohttp_client import async_create_clientsession
from homeassistant.helpers.device_registry import format_mac
from homeassistant.helpers.selector import (
    TextSelector,
    TextSelectorConfig,
    TextSelectorType,
)
from homeassistant.helpers.service_info.ssdp import (
    ATTR_UPNP_FRIENDLY_NAME,
    ATTR_UPNP_PRESENTATION_URL,
    ATTR_UPNP_SERIAL,
    SsdpServiceInfo,
)
from slugify import slugify

from .const import DOMAIN, LOGGER, MAC_ADDRESS_KEY

if TYPE_CHECKING:
    from collections.abc import Mapping
from .scrapper import (
    StiebelEltronScrapingClient,
    StiebelEltronScrapingClientAuthenticationError,
    StiebelEltronScrapingClientCommunicationError,
    StiebelEltronScrapingClientError,
)


class StiebelEltronIsgHttpFlowHandler(ConfigFlow, domain=DOMAIN):
    """Config flow for Stiebel Eltron ISG without Modbus."""

    VERSION = 1

    def __init__(self) -> None:
        """Initialize the flow."""
        self.config: dict[str, Any] = {}

    async def async_step_user(
        self,
        user_input: dict | None = None,
    ) -> ConfigFlowResult:
        """Handle a flow initialized by the user."""
        errors: dict[str, str] = {}

        if user_input is not None:
            self.config[CONF_HOST] = user_input[CONF_HOST]
            name = (user_input.get(CONF_NAME) or "").strip()
            credentials = _credentials(user_input)

            errors, mac_address = await self._async_validate(
                self.config[CONF_HOST], credentials
            )
            if not errors:
                LOGGER.debug("Discovered device at %s", self.config[CONF_HOST])
                # set a unique ID based on the MAC address
                await self._format_and_set_unique_id(mac_address)

                data = {CONF_HOST: self.config[CONF_HOST], **credentials}
                if name:
                    data[CONF_NAME] = name
                return self.async_create_entry(
                    title=name or self.config[CONF_HOST],
                    data=data,
                )

        suggested_values = {
            key: value
            for key, value in {**self.config, **(user_input or {})}.items()
            if key in (CONF_HOST, CONF_NAME, CONF_USERNAME)
        }
        return self.async_show_form(
            step_id="user",
            data_schema=self.add_suggested_values_to_schema(
                _host_schema(with_name=True),
                suggested_values,
            ),
            errors=errors,
        )

    async def async_step_reauth(
        self, entry_data: Mapping[str, Any]
    ) -> ConfigFlowResult:
        """Start a reauthentication: the ISG asks for (new) credentials."""
        self.config[CONF_HOST] = entry_data[CONF_HOST]
        return await self.async_step_reauth_confirm()

    async def async_step_reauth_confirm(
        self, user_input: dict | None = None
    ) -> ConfigFlowResult:
        """Ask for the ISG user name and password."""
        errors: dict[str, str] = {}
        entry = self._get_reauth_entry()
        if user_input is not None:
            credentials = _credentials(user_input)
            errors, _ = await self._async_validate(entry.data[CONF_HOST], credentials)
            if not errors:
                return self.async_update_reload_and_abort(
                    entry, data_updates=credentials
                )

        return self.async_show_form(
            step_id="reauth_confirm",
            data_schema=_credentials_schema(entry.data.get(CONF_USERNAME)),
            description_placeholders={CONF_HOST: entry.data[CONF_HOST]},
            errors=errors,
        )

    async def async_step_reconfigure(
        self, user_input: dict | None = None
    ) -> ConfigFlowResult:
        """Change host or login of an existing ISG."""
        errors: dict[str, str] = {}
        entry = self._get_reconfigure_entry()
        if user_input is not None:
            credentials = _credentials(_with_stored_password(user_input, entry.data))
            errors, mac_address = await self._async_validate(
                user_input[CONF_HOST], credentials
            )
            if not errors:
                await self._format_and_set_unique_id(mac_address, abort=False)
                self._abort_if_unique_id_mismatch(reason="wrong_device")
                data = {
                    key: value
                    for key, value in entry.data.items()
                    if key not in (CONF_USERNAME, CONF_PASSWORD)
                }
                return self.async_update_reload_and_abort(
                    entry,
                    data={**data, CONF_HOST: user_input[CONF_HOST], **credentials},
                )

        return self.async_show_form(
            step_id="reconfigure",
            data_schema=self.add_suggested_values_to_schema(
                _host_schema(with_name=False),
                {
                    CONF_HOST: entry.data[CONF_HOST],
                    CONF_USERNAME: entry.data.get(CONF_USERNAME),
                },
            ),
            errors=errors,
        )

    async def _async_validate(
        self, host: str, credentials: dict[str, str]
    ) -> tuple[dict[str, str], str]:
        """Connect, log in if needed and read the MAC address."""
        # a session of its own for this check, with the login cookie; closed
        # below, not left open until Home Assistant stops
        session = async_create_clientsession(
            self.hass, auto_cleanup=False, cookie_jar=aiohttp.CookieJar(unsafe=True)
        )
        client = StiebelEltronScrapingClient(
            host=host,
            session=session,
            username=credentials.get(CONF_USERNAME),
            password=credentials.get(CONF_PASSWORD),
        )
        try:
            # verify that it looks like a Stiebel Eltron ISG
            await client.async_test_connect()
            mac_address = (await client.async_get_mac_address()).get(MAC_ADDRESS_KEY)
        except StiebelEltronScrapingClientAuthenticationError as exception:
            LOGGER.warning(exception)
            return {"base": "invalid_auth"}, ""
        except StiebelEltronScrapingClientCommunicationError as exception:
            LOGGER.error(exception)
            return {"base": "cannot_connect"}, ""
        except StiebelEltronScrapingClientError as exception:
            LOGGER.exception(exception)
            return {"base": "unknown"}, ""
        finally:
            await client.async_close()
        if not mac_address:
            LOGGER.error("Could not retrieve the MAC address of the ISG")
            return {"base": "unknown"}, ""
        return {}, mac_address

    async def async_step_ssdp(
        self, discovery_info: SsdpServiceInfo
    ) -> ConfigFlowResult:
        """Prepare configuration for a SSDP discovered device."""
        LOGGER.info("Discovered SSDP device with UPnP info: %s", discovery_info.upnp)
        url = urlsplit(discovery_info.upnp[ATTR_UPNP_PRESENTATION_URL])
        mac_address = format_mac(discovery_info.upnp[ATTR_UPNP_SERIAL])
        LOGGER.debug("Found MAC address from UPnP: %s", mac_address)

        self.config = {CONF_HOST: url.hostname}

        self._async_abort_entries_match({CONF_HOST: self.config[CONF_HOST]})

        # set a unique ID based on the MAC address
        await self._format_and_set_unique_id(mac_address)

        self.context["title_placeholders"] = {
            CONF_NAME: discovery_info.upnp[ATTR_UPNP_FRIENDLY_NAME],
            CONF_HOST: self.config[CONF_HOST],
        }

        return await self.async_step_user()

    async def _format_and_set_unique_id(
        self, mac_address: str, *, abort: bool = True
    ) -> None:
        """Format the MAC address and use it for unique ID."""
        await self.async_set_unique_id(slugify(mac_address))
        if abort:
            self._abort_if_unique_id_configured(updates=self.config)


def _with_stored_password(
    user_input: Mapping[str, Any], stored: Mapping[str, Any]
) -> Mapping[str, Any]:
    """
    Return the form input with the stored password for an unchanged login.

    The reconfigure form never shows the password, so an empty password with
    the same user name keeps the password stored in the entry.
    """
    username = (user_input.get(CONF_USERNAME) or "").strip()
    if (
        username
        and not user_input.get(CONF_PASSWORD)
        and username == stored.get(CONF_USERNAME)
        and stored.get(CONF_PASSWORD)
    ):
        return {**user_input, CONF_PASSWORD: stored[CONF_PASSWORD]}
    return user_input


def _credentials(user_input: Mapping[str, Any]) -> dict[str, str]:
    """Return user name and password if both are given."""
    username = (user_input.get(CONF_USERNAME) or "").strip()
    password = user_input.get(CONF_PASSWORD) or ""
    if username and password:
        return {CONF_USERNAME: username, CONF_PASSWORD: password}
    return {}


def _credentials_schema(username: str | None) -> vol.Schema:
    """Form for the ISG login."""
    return vol.Schema(
        {
            vol.Required(CONF_USERNAME, default=username or ""): str,
            vol.Required(CONF_PASSWORD): TextSelector(
                TextSelectorConfig(type=TextSelectorType.PASSWORD)
            ),
        }
    )


def _host_schema(*, with_name: bool) -> vol.Schema:
    """Form for the address (and name) of the ISG and its optional login."""
    fields: dict[Any, Any] = {vol.Required(CONF_HOST): str}
    if with_name:
        fields[vol.Optional(CONF_NAME)] = str
    fields[vol.Optional(CONF_USERNAME)] = str
    fields[vol.Optional(CONF_PASSWORD)] = TextSelector(
        TextSelectorConfig(type=TextSelectorType.PASSWORD)
    )
    return vol.Schema(fields)
