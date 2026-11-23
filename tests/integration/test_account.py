#
# Odoo: Cliente de API en Python - Pruebas.
# Copyright (C) Dinn Odoo <https://www.dinnodoo.com>
#

"""Pruebas de integración del modelo de movimientos contables."""

from os import getenv

import pytest

from odoo_api_client.models.account.move import AccountMove
from tests.integration.environment import required_env

pytestmark = pytest.mark.integration


@pytest.fixture(scope='module')
def client() -> AccountMove:
    """
    Cliente de movimientos contables con las credenciales del entorno.

    :return: Cliente de AccountMove.
    :rtype: AccountMove
    """
    return AccountMove()


def test_count_account_move(client: AccountMove, *, verbose: bool) -> None:
    """Cuenta los movimientos contables en el estado indicado."""
    account_move_status = getenv(
        'TEST_ODOO_ACCOUNT_MOVE_STATUS', 'posted'
    ).strip()

    count = client.search_count([['state', '=', account_move_status]])

    assert count >= 0
    if verbose:
        print('test_count_account_move(): Cantidad ', count)


def test_get_account_move(client: AccountMove, *, verbose: bool) -> None:
    """Obtiene el movimiento contable indicado con su información."""
    account_move_id = required_env('TEST_ODOO_ACCOUNT_MOVE_ID')

    account_move = client.get_account_move(account_move_id)

    assert account_move['id'] == int(account_move_id)
    if verbose:
        print('test_get_account_move(): Información ', account_move)
