"""Fake Odoo for the unit tests."""

from dataclasses import dataclass
from typing import Self

from odoo_api_client import OdooValue

# Dummy test credentials (they do not belong to any Odoo).
HOST = 'https://odoo.example'
DATABASE = 'database'
USER = 'user@example.com'
PASSWORD = 'fake-password'
CREDENTIALS = {
    'api_host': HOST,
    'api_database': DATABASE,
    'api_user': USER,
    'api_password': PASSWORD,
}

# UID returned by the fake Odoo on authentication.
UID = 7

# What Odoo returns when a write or unlink succeeds.
ODOO_SUCCESS = True


@dataclass
class Call:

    """
    Call to ``execute_kw`` received by the fake Odoo.

    :param tuple credentials: Database, UID and password sent.
    :param str model: Odoo model.
    :param str method: Method executed.
    :param object args: Positional arguments of the method.
    :param object kwargs: Keyword arguments of the method (None if none
        were sent).
    """

    credentials: tuple[object, object, object]
    model: str
    method: str
    args: object
    kwargs: object = None


class FakeOdoo:

    """
    Fake Odoo that replaces ``xmlrpc.client.ServerProxy``.

    It serves the ``common`` (``authenticate``) and ``object``
    (``execute_kw``) endpoints. Responses to ``execute_kw`` are scheduled
    per model and method with :meth:`respond` and returned in order; if a
    response is an exception, it is raised.
    """

    def __init__(self) -> None:
        """Create the fake Odoo with no scheduled responses."""
        self.urls: list[str] = []
        self.uid: object = UID
        self.auth_error: Exception | None = None
        self.auth_calls: list[tuple[object, ...]] = []
        self.calls: list[Call] = []
        self._responses: dict[tuple[str, str], list[object]] = {}

    def server_proxy(self, uri: str) -> Self:
        """
        Replace ``xmlrpc.client.ServerProxy``.

        :param str uri: URL of the XML-RPC endpoint.
        :return: This same fake Odoo.
        :rtype: FakeOdoo
        """
        self.urls.append(uri)
        return self

    def respond(
        self, model: str, method: str, *responses: OdooValue | Exception
    ) -> None:
        """
        Schedule the responses for a method of a model.

        :param str model: Odoo model.
        :param str method: Method of the model.
        :param responses: Responses, in the order they are returned.
            An exception is raised instead of being returned.
        """
        self._responses.setdefault((model, method), []).extend(responses)

    def respond_raw(self, model: str, method: str, response: object) -> None:
        """
        Schedule a response that Odoo does not return over XML-RPC.

        :param str model: Odoo model.
        :param str method: Method of the model.
        :param object response: Response to return.
        """
        self._responses.setdefault((model, method), []).append(response)

    def authenticate(
        self,
        database: object,
        user: object,
        password: object,
        context: object,
    ) -> object:
        """
        Simulate ``common.authenticate``.

        :return: The UID set in :attr:`uid`.
        :rtype: object
        """
        self.auth_calls.append((database, user, password, context))
        if self.auth_error is not None:
            raise self.auth_error
        return self.uid

    def execute_kw(
        self,
        database: object,
        uid: object,
        password: object,
        model: str,
        method: str,
        args: object,
        kwargs: object = None,
    ) -> object:
        """
        Simulate ``object.execute_kw`` with the scheduled responses.

        :return: The next response scheduled for the model and the
            method.
        :rtype: object
        :raises AssertionError: If there is no scheduled response.
        """
        self.calls.append(
            Call((database, uid, password), model, method, args, kwargs)
        )
        responses = self._responses.get((model, method))
        if not responses:
            raise AssertionError(f'Llamada no programada: {model}.{method}')
        response = responses.pop(0)
        if isinstance(response, Exception):
            raise response
        return response

    def calls_to(self, model: str, method: str) -> list[Call]:
        """
        Get the calls received for a method of a model.

        :param str model: Odoo model.
        :param str method: Method of the model.
        :return: Calls received, in order.
        :rtype: list[Call]
        """
        return [
            call
            for call in self.calls
            if call.model == model and call.method == method
        ]
