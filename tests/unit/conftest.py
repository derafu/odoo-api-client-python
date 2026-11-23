#
# Odoo: Cliente de API en Python - Pruebas.
# Copyright (C) Dinn Odoo <https://www.dinnodoo.com>
#

"""Fixtures de las pruebas unitarias."""

import time
import xmlrpc.client

import pytest

from tests.unit.fake_odoo import FakeOdoo

CREDENTIAL_VARIABLES = (
    'ODOO_API_HOST',
    'ODOO_API_DATABASE',
    'ODOO_API_USER',
    'ODOO_API_PASSWORD',
)


@pytest.fixture(autouse=True)
def sleeps(monkeypatch: pytest.MonkeyPatch) -> list[float]:
    """
    Evita la espera del cliente antes de cada solicitud.

    :return: Esperas solicitadas por el cliente, en segundos.
    :rtype: list[float]
    """
    requested: list[float] = []
    monkeypatch.setattr(time, 'sleep', requested.append)
    return requested


@pytest.fixture
def odoo(monkeypatch: pytest.MonkeyPatch) -> FakeOdoo:
    """
    Odoo simulado en lugar de las conexiones XML-RPC.

    Además, quita las credenciales del entorno, para que las pruebas no
    dependan de las variables de quien las ejecuta.

    :return: Odoo simulado.
    :rtype: FakeOdoo
    """
    fake = FakeOdoo()
    monkeypatch.setattr(xmlrpc.client, 'ServerProxy', fake.server_proxy)
    for variable in CREDENTIAL_VARIABLES:
        monkeypatch.delenv(variable, raising=False)
    return fake
