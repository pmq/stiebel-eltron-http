"""Tests for the requests, checks and errors of the ISG web client."""

# This project uses unittest discovery.
# ruff: noqa: PT009, PT027, SLF001

from typing import Self
from unittest import IsolatedAsyncioTestCase
from unittest.mock import AsyncMock, MagicMock, patch

import aiohttp

from custom_components.stiebel_eltron_http import scrapper
from custom_components.stiebel_eltron_http.isg_values import (
    PAGE_DIAGNOSIS_SYSTEM,
    PAGE_INFO_SYSTEM,
)
from custom_components.stiebel_eltron_http.scrapper import (
    StiebelEltronScrapingClient,
    StiebelEltronScrapingClientAuthenticationError,
    StiebelEltronScrapingClientCommunicationError,
)

ISG_PAGE = "<html><head><title>STIEBEL ELTRON Reglersteuerung</title></head></html>"


class _Response:
    """An aiohttp response that answers with a status and a text."""

    def __init__(self, status: int = 200, text: str = ISG_PAGE) -> None:
        self.status = status
        self._text = text

    def raise_for_status(self) -> None:
        if self.status >= 400:  # noqa: PLR2004
            raise aiohttp.ClientResponseError(
                MagicMock(), (), status=self.status, message="error"
            )

    async def text(self, **_kwargs: str) -> str:
        return self._text

    async def __aenter__(self) -> Self:
        return self

    async def __aexit__(self, *_args: object) -> None:
        return None


def _client(request: MagicMock, host: str = "1.2.3.4") -> StiebelEltronScrapingClient:
    session = MagicMock()
    session.request = request
    session.close = AsyncMock()
    return StiebelEltronScrapingClient(host=host, session=session)


class ScrapingClientTests(IsolatedAsyncioTestCase):
    """Requests, login errors and time limits of the client."""

    async def test_ipv6_hosts_get_brackets(self) -> None:
        """An IPv6 address is put in brackets in the URL."""
        request = MagicMock(return_value=_Response())

        await _client(request, host="fd00::1").async_test_connect()

        self.assertEqual(request.call_args.kwargs["url"], "http://[fd00::1]/")

    async def test_rejected_login_is_an_authentication_error(self) -> None:
        """The ISG refusing access is reported as a wrong login."""
        for status in (401, 403):
            with self.subTest(status=status):
                client = _client(MagicMock(return_value=_Response(status=status)))
                with self.assertRaises(StiebelEltronScrapingClientAuthenticationError):
                    await client.async_test_connect()

    async def test_close_closes_the_session(self) -> None:
        """A client used for a check closes its session."""
        client = _client(MagicMock())

        await client.async_close()

        client._session.close.assert_awaited_once()

    async def test_a_poll_stops_reading_at_its_time_limit(self) -> None:
        """Pages past the time limit are left for the next poll, slow ones too."""
        client = _client(MagicMock())
        client._pages = {
            PAGE_INFO_SYSTEM: "/?s=1,0",
            PAGE_DIAGNOSIS_SYSTEM: "/?s=2,7",
        }
        client._pages_complete = True
        get = AsyncMock(return_value=ISG_PAGE)

        with (
            patch.object(client, "_get", get),
            patch.object(scrapper, "HTTP_POLL_TIME_LIMIT", -1),
            self.assertRaisesRegex(
                StiebelEltronScrapingClientCommunicationError, "skipped"
            ),
        ):
            await client.async_fetch_all()

        get.assert_not_awaited()
        self.assertIsNone(client._slow_read_at)

    async def test_pages_are_parsed_off_the_event_loop(self) -> None:
        """A full read parses the pages in an executor."""
        client = _client(MagicMock())
        client._pages = {PAGE_INFO_SYSTEM: "/?s=1,0"}
        client._pages_complete = True

        with (
            patch.object(client, "_get", AsyncMock(return_value=ISG_PAGE)),
            patch.object(
                scrapper, "_parse_pages", wraps=scrapper._parse_pages
            ) as parse,
        ):
            await client.async_fetch_all()

        parse.assert_called_once()
