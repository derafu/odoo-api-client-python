"""Fixtures for the unit tests."""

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
    Skip the client's wait before each request.

    :return: Waits requested by the client, in seconds.
    :rtype: list[float]
    """
    requested: list[float] = []
    monkeypatch.setattr(time, 'sleep', requested.append)
    return requested


@pytest.fixture
def odoo(monkeypatch: pytest.MonkeyPatch) -> FakeOdoo:
    """
    Provide a fake Odoo in place of the XML-RPC connections.

    It also removes the credentials from the environment, so the tests do
    not depend on the variables of whoever runs them.

    :return: Fake Odoo.
    :rtype: FakeOdoo
    """
    fake = FakeOdoo()
    monkeypatch.setattr(xmlrpc.client, 'ServerProxy', fake.server_proxy)
    for variable in CREDENTIAL_VARIABLES:
        monkeypatch.delenv(variable, raising=False)
    return fake
