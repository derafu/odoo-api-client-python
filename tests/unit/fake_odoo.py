#
# Odoo: Cliente de API en Python - Pruebas.
# Copyright (C) Dinn Odoo <https://www.dinnodoo.com>
#

"""Odoo simulado para las pruebas unitarias."""

from dataclasses import dataclass

from odoo_api_client import OdooValue

# Credenciales ficticias de las pruebas (no corresponden a ningún Odoo).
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

# UID que entrega el Odoo simulado al autenticar.
UID = 7


@dataclass
class Call:

    """
    Llamada a ``execute_kw`` recibida por el Odoo simulado.

    :param tuple credentials: Base de datos, UID y contraseña enviados.
    :param str model: Modelo de Odoo.
    :param str method: Método ejecutado.
    :param object args: Argumentos posicionales del método.
    :param object kwargs: Argumentos con nombre del método (None si no
        se enviaron).
    """

    credentials: tuple[object, object, object]
    model: str
    method: str
    args: object
    kwargs: object = None


class FakeOdoo:

    """
    Odoo simulado que reemplaza a ``xmlrpc.client.ServerProxy``.

    Atiende los endpoints ``common`` (``authenticate``) y ``object``
    (``execute_kw``). Las respuestas de ``execute_kw`` se programan por
    modelo y método con :meth:`respond` y se entregan en orden; si una
    respuesta es una excepción, se lanza.
    """

    def __init__(self) -> None:
        """Crea el Odoo simulado sin respuestas programadas."""
        self.urls: list[str] = []
        self.uid: object = UID
        self.auth_error: Exception | None = None
        self.auth_calls: list[tuple[object, ...]] = []
        self.calls: list[Call] = []
        self._responses: dict[tuple[str, str], list[object]] = {}

    def server_proxy(self, uri: str) -> FakeOdoo:
        """
        Reemplaza a ``xmlrpc.client.ServerProxy``.

        :param str uri: URL del endpoint XML-RPC.
        :return: El mismo Odoo simulado.
        :rtype: FakeOdoo
        """
        self.urls.append(uri)
        return self

    def respond(
        self, model: str, method: str, *responses: OdooValue | Exception
    ) -> None:
        """
        Programa las respuestas de un método de un modelo.

        :param str model: Modelo de Odoo.
        :param str method: Método del modelo.
        :param responses: Respuestas, en el orden en que se entregan.
            Una excepción se lanza en vez de responder.
        """
        self._responses.setdefault((model, method), []).extend(responses)

    def respond_raw(self, model: str, method: str, response: object) -> None:
        """
        Programa una respuesta que Odoo no entrega por XML-RPC.

        :param str model: Modelo de Odoo.
        :param str method: Método del modelo.
        :param object response: Respuesta a entregar.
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
        Simula ``common.authenticate``.

        :return: El UID configurado en :attr:`uid`.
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
        Simula ``object.execute_kw`` con las respuestas programadas.

        :return: La siguiente respuesta programada para el modelo y el
            método.
        :rtype: object
        :raises AssertionError: Si no hay una respuesta programada.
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
        Obtiene las llamadas recibidas para un método de un modelo.

        :param str model: Modelo de Odoo.
        :param str method: Método del modelo.
        :return: Llamadas recibidas, en orden.
        :rtype: list[Call]
        """
        return [
            call
            for call in self.calls
            if call.model == model and call.method == method
        ]
