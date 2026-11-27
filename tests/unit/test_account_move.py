"""Tests for AccountMove.get_account_move."""

import pytest

from odoo_api_client import OdooApiError
from odoo_api_client.models.account.move import AccountMove
from tests.unit.fake_odoo import CREDENTIALS, FakeOdoo

MOVE_ID = 10
LINE_ID = 11
LINE_WITHOUT_PRODUCT_ID = 12
PARTNER_ID = 20
PARENT_ID = 21
COMPANY_ID = 30
PAYMENT_ID = 40
PRODUCT_ID = 50
TAX_ID = 60


def test_get_account_move_includes_related_records(odoo: FakeOdoo) -> None:
    """Lines, products, taxes, customer, company and payment are added."""
    odoo.respond(
        'account.move',
        'read',
        [
            {
                'id': MOVE_ID,
                'partner_id': [PARTNER_ID, 'Cliente'],
                'company_id': [COMPANY_ID, 'Empresa'],
                'payment_id': [PAYMENT_ID, 'Pago'],
            }
        ],
    )
    odoo.respond(
        'account.move.line',
        'search_read',
        [
            {
                'id': LINE_ID,
                'product_id': [PRODUCT_ID, 'Producto'],
                'tax_ids': [TAX_ID],
            },
            {
                'id': LINE_WITHOUT_PRODUCT_ID,
                'product_id': False,
                'tax_ids': [],
            },
        ],
    )
    odoo.respond('product.template', 'read', [{'id': PRODUCT_ID}])
    odoo.respond('account.tax', 'read', [{'id': TAX_ID}])
    odoo.respond(
        'res.partner',
        'read',
        [{'id': PARTNER_ID, 'parent_id': [PARENT_ID, 'Matriz']}],
    )
    odoo.respond('res.partner', 'search_read', [{'id': PARENT_ID}])
    odoo.respond('res.company', 'read', [{'id': COMPANY_ID}])
    odoo.respond('account.payment', 'read', [{'id': PAYMENT_ID}])

    move = AccountMove(**CREDENTIALS).get_account_move(
        str(MOVE_ID), action_data_account={'fields': ['id']}
    )

    assert move['lines'] == [
        {
            'id': LINE_ID,
            'product_id': [PRODUCT_ID, 'Producto'],
            'tax_ids': [TAX_ID],
            'product': {'id': PRODUCT_ID},
            'taxes': [{'id': TAX_ID}],
        },
        {
            'id': LINE_WITHOUT_PRODUCT_ID,
            'product_id': False,
            'tax_ids': [],
            'taxes': [],
        },
    ]
    assert move['partner'] == {
        'id': PARTNER_ID,
        'parent_id': [PARENT_ID, 'Matriz'],
        'parent': {'id': PARENT_ID},
    }
    assert move['company'] == {'id': COMPANY_ID}
    assert move['payment'] == {'id': PAYMENT_ID}
    [read] = odoo.calls_to('account.move', 'read')
    assert read.args == [[MOVE_ID]]
    assert read.kwargs == {'fields': ['id']}
    [lines] = odoo.calls_to('account.move.line', 'search_read')
    assert lines.args == [[['move_id', '=', MOVE_ID]]]


def test_get_account_move_omits_related_records_not_found(
    odoo: FakeOdoo,
) -> None:
    """A missing product, parent, company or payment is omitted."""
    odoo.respond(
        'account.move',
        'read',
        [
            {
                'id': MOVE_ID,
                'partner_id': [PARTNER_ID, 'Cliente'],
                'company_id': [COMPANY_ID, 'Empresa'],
                'payment_id': [PAYMENT_ID, 'Pago'],
            }
        ],
    )
    odoo.respond(
        'account.move.line',
        'search_read',
        [{'id': LINE_ID, 'product_id': [PRODUCT_ID, 'P'], 'tax_ids': False}],
    )
    odoo.respond('product.template', 'read', [])
    odoo.respond(
        'res.partner',
        'read',
        [{'id': PARTNER_ID, 'parent_id': [PARENT_ID, 'Matriz']}],
    )
    odoo.respond('res.partner', 'search_read', [])
    odoo.respond('res.company', 'read', [])
    odoo.respond('account.payment', 'read', [])

    move = AccountMove(**CREDENTIALS).get_account_move(MOVE_ID)

    assert move['lines'] == [
        {
            'id': LINE_ID,
            'product_id': [PRODUCT_ID, 'P'],
            'tax_ids': False,
            'product': {},
            'taxes': [],
        }
    ]
    assert move['partner'] == {
        'id': PARTNER_ID,
        'parent_id': [PARENT_ID, 'Matriz'],
    }
    assert 'company' not in move
    assert 'payment' not in move


def test_get_account_move_without_relations(odoo: FakeOdoo) -> None:
    """Without customer, company or payment, those models are not queried."""
    odoo.respond(
        'account.move',
        'read',
        [
            {
                'id': MOVE_ID,
                'partner_id': False,
                'company_id': False,
                'payment_id': False,
            }
        ],
    )
    odoo.respond('account.move.line', 'search_read', [])

    move = AccountMove(**CREDENTIALS).get_account_move(MOVE_ID)

    assert move['lines'] == []
    assert {call.model for call in odoo.calls} == {
        'account.move',
        'account.move.line',
    }


def test_get_account_move_partner_not_found(odoo: FakeOdoo) -> None:
    """If the customer does not exist, the move omits it."""
    odoo.respond(
        'account.move', 'read', [{'id': MOVE_ID, 'partner_id': [PARTNER_ID]}]
    )
    odoo.respond('account.move.line', 'search_read', [])
    odoo.respond('res.partner', 'read', [])

    move = AccountMove(**CREDENTIALS).get_account_move(MOVE_ID)

    assert 'partner' not in move


def test_get_account_move_not_found_raises(odoo: FakeOdoo) -> None:
    """A move that does not exist is an error."""
    odoo.respond('account.move', 'read', [])

    with pytest.raises(OdooApiError, match=f'ID -> {MOVE_ID}'):
        AccountMove(**CREDENTIALS).get_account_move(MOVE_ID)


def test_get_account_move_sends_each_option_to_its_model(
    odoo: FakeOdoo,
) -> None:
    """Each action_data reaches the read of the matching model."""
    odoo.respond(
        'account.move',
        'read',
        [
            {
                'id': MOVE_ID,
                'partner_id': False,
                'company_id': [COMPANY_ID, 'Empresa'],
                'payment_id': [PAYMENT_ID, 'Pago'],
            }
        ],
    )
    odoo.respond(
        'account.move.line',
        'search_read',
        [
            {
                'id': LINE_ID,
                'product_id': [PRODUCT_ID, 'P'],
                'tax_ids': [TAX_ID],
            }
        ],
    )
    odoo.respond('product.template', 'read', [{'id': PRODUCT_ID}])
    odoo.respond('account.tax', 'read', [])
    odoo.respond('res.company', 'read', [{'id': COMPANY_ID}])
    odoo.respond('account.payment', 'read', [{'id': PAYMENT_ID}])

    move = AccountMove(**CREDENTIALS).get_account_move(
        MOVE_ID,
        action_data_account={'fields': ['move']},
        action_data_account_line={'fields': ['line']},
        action_data_product={'fields': ['product']},
        action_data_company={'fields': ['company']},
        action_data_payment={'fields': ['payment']},
    )

    # A tax that does not exist is not added to the line.
    lines = move['lines']
    assert isinstance(lines, list)
    assert lines[0] == {
        'id': LINE_ID,
        'product_id': [PRODUCT_ID, 'P'],
        'tax_ids': [TAX_ID],
        'product': {'id': PRODUCT_ID},
        'taxes': [],
    }
    assert {
        (call.model, call.method): call.kwargs
        for call in odoo.calls
        if call.model != 'account.tax'
    } == {
        ('account.move', 'read'): {'fields': ['move']},
        ('account.move.line', 'search_read'): {'fields': ['line']},
        ('product.template', 'read'): {'fields': ['product']},
        ('res.company', 'read'): {'fields': ['company']},
        ('account.payment', 'read'): {'fields': ['payment']},
    }
