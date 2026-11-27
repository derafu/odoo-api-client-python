"""Integration tests for the account move model."""

from os import getenv

import pytest

from odoo_api_client.models.account.move import AccountMove
from tests.integration.environment import required_env

pytestmark = pytest.mark.integration


@pytest.fixture(scope='module')
def client() -> AccountMove:
    """
    Create an account move client with the environment credentials.

    :return: AccountMove client.
    :rtype: AccountMove
    """
    return AccountMove()


def test_count_account_move(client: AccountMove, *, verbose: bool) -> None:
    """The account moves in the given state are counted."""
    account_move_status = getenv(
        'TEST_ODOO_ACCOUNT_MOVE_STATUS', 'posted'
    ).strip()

    count = client.search_count([['state', '=', account_move_status]])

    assert count >= 0
    if verbose:
        print('test_count_account_move(): Cantidad ', count)


def test_get_account_move(client: AccountMove, *, verbose: bool) -> None:
    """The given account move is returned with its information."""
    account_move_id = required_env('TEST_ODOO_ACCOUNT_MOVE_ID')

    account_move = client.get_account_move(account_move_id)

    assert account_move['id'] == int(account_move_id)
    if verbose:
        print('test_get_account_move(): Información ', account_move)
