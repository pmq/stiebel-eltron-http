"""The reconfigure form keeps the stored password unless the login changes."""

# This project uses unittest discovery.
# ruff: noqa: PT009

from unittest import TestCase

from custom_components.stiebel_eltron_http.config_flow import (
    _credentials,
    _with_stored_password,
)

STORED = {"host": "1.2.3.4", "username": "user", "password": "secret"}


class ReconfigureLoginTests(TestCase):
    """Login handling of the reconfigure step."""

    def test_unchanged_user_keeps_the_stored_password(self) -> None:
        """An empty password with the same user name keeps the stored one."""
        form = {"host": "1.2.3.4", "username": "user", "password": ""}
        self.assertEqual(
            _credentials(_with_stored_password(form, STORED)),
            {"username": "user", "password": "secret"},
        )

    def test_a_new_password_replaces_the_stored_one(self) -> None:
        """A password typed into the form is used."""
        form = {"host": "1.2.3.4", "username": "user", "password": "new"}
        self.assertEqual(
            _credentials(_with_stored_password(form, STORED))["password"], "new"
        )

    def test_another_user_needs_its_password(self) -> None:
        """The stored password is never sent for another user name."""
        form = {"host": "1.2.3.4", "username": "other", "password": ""}
        self.assertEqual(_credentials(_with_stored_password(form, STORED)), {})

    def test_an_empty_user_name_removes_the_login(self) -> None:
        """Clearing the user name switches the login off."""
        form = {"host": "1.2.3.4", "username": "", "password": ""}
        self.assertEqual(_credentials(_with_stored_password(form, STORED)), {})
