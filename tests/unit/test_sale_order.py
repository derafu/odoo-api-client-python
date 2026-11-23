#
# Odoo: Cliente de API en Python - Pruebas.
# Copyright (C) Dinn Odoo <https://www.dinnodoo.com>
#

"""Pruebas de SaleOrder.get_sale_order."""

import pytest

from odoo_api_client import ApiException
from odoo_api_client.models.sale.order import SaleOrder
from tests.unit.fake_odoo import CREDENTIALS, FakeOdoo

SALE_ID = 1
PARTNER_ID = 2
COMPANY_ID = 3
DONE_TRANSACTION_ID = 4
PENDING_TRANSACTION_ID = 5
PRODUCT_ID = 6
TAX_ID = 7
PARENT_ID = 8


def test_get_sale_order_includes_related_records(odoo: FakeOdoo) -> None:
    """Agrega líneas, productos, impuestos, empresa y pagos hechos."""
    odoo.respond(
        'sale.order',
        'read',
        [
            {
                'id': SALE_ID,
                'partner_id': [PARTNER_ID, 'Cliente'],
                'company_id': [COMPANY_ID, 'Empresa'],
                'transaction_ids': [
                    DONE_TRANSACTION_ID,
                    PENDING_TRANSACTION_ID,
                ],
            }
        ],
    )
    odoo.respond(
        'sale.order.line',
        'search_read',
        [{'product_id': [PRODUCT_ID, 'Producto'], 'tax_id': [TAX_ID]}],
    )
    odoo.respond('product.template', 'read', [{'id': PRODUCT_ID}])
    odoo.respond('account.tax', 'read', [{'id': TAX_ID}])
    odoo.respond('res.partner', 'read', [{'id': PARTNER_ID}])
    odoo.respond('res.company', 'read', [{'id': COMPANY_ID}])
    odoo.respond(
        'payment.transaction',
        'search_read',
        [{'id': DONE_TRANSACTION_ID}],
        [],
    )

    sale = SaleOrder(**CREDENTIALS).get_sale_order(str(SALE_ID))

    assert sale['lines'] == [
        {
            'product_id': [PRODUCT_ID, 'Producto'],
            'tax_id': [TAX_ID],
            'product': {'id': PRODUCT_ID},
            'taxes': [{'id': TAX_ID}],
        }
    ]
    assert sale['partner'] == {'id': PARTNER_ID}
    assert sale['company'] == {'id': COMPANY_ID}
    assert sale['transactions'] == [{'id': DONE_TRANSACTION_ID}]
    assert [
        call.args
        for call in odoo.calls_to('payment.transaction', 'search_read')
    ] == [
        [[['id', '=', DONE_TRANSACTION_ID], ['state', '=', 'done']]],
        [[['id', '=', PENDING_TRANSACTION_ID], ['state', '=', 'done']]],
    ]


def test_get_sale_order_uses_parent_partner(odoo: FakeOdoo) -> None:
    """Si el cliente tiene empresa padre, se entrega la empresa padre."""
    odoo.respond(
        'sale.order',
        'read',
        [
            {
                'id': SALE_ID,
                'partner_id': [PARTNER_ID, 'Contacto'],
                'company_id': False,
                'transaction_ids': [],
            }
        ],
    )
    odoo.respond('sale.order.line', 'search_read', [])
    odoo.respond(
        'res.partner',
        'read',
        [{'id': PARTNER_ID, 'parent_id': [PARENT_ID, 'Empresa']}],
        [{'id': PARENT_ID}],
    )

    sale = SaleOrder(**CREDENTIALS).get_sale_order(SALE_ID)

    assert sale['partner'] == {'id': PARENT_ID}
    assert 'company' not in sale


def test_get_sale_order_keeps_partner_when_parent_not_found(
    odoo: FakeOdoo,
) -> None:
    """Si la empresa padre no existe, se mantiene el cliente."""
    odoo.respond(
        'sale.order',
        'read',
        [
            {
                'id': SALE_ID,
                'partner_id': [PARTNER_ID, 'Contacto'],
                'company_id': [COMPANY_ID, 'Empresa'],
                'transaction_ids': [],
            }
        ],
    )
    odoo.respond(
        'sale.order.line',
        'search_read',
        [{'product_id': [PRODUCT_ID, 'Producto'], 'tax_id': False}],
    )
    odoo.respond('product.template', 'read', [])
    odoo.respond(
        'res.partner',
        'read',
        [{'id': PARTNER_ID, 'parent_id': [PARENT_ID, 'Empresa']}],
        [],
    )
    odoo.respond('res.company', 'read', [])

    sale = SaleOrder(**CREDENTIALS).get_sale_order(SALE_ID)

    assert sale['partner'] == {
        'id': PARTNER_ID,
        'parent_id': [PARENT_ID, 'Empresa'],
    }
    assert sale['lines'] == [
        {
            'product_id': [PRODUCT_ID, 'Producto'],
            'tax_id': False,
            'product': {},
            'taxes': [],
        }
    ]
    assert 'company' not in sale


def test_get_sale_order_without_partner(odoo: FakeOdoo) -> None:
    """Sin cliente ni pagos, no se consultan esos modelos."""
    odoo.respond(
        'sale.order',
        'read',
        [
            {
                'id': SALE_ID,
                'partner_id': False,
                'company_id': False,
                'transaction_ids': False,
            }
        ],
    )
    odoo.respond('sale.order.line', 'search_read', [])

    sale = SaleOrder(**CREDENTIALS).get_sale_order(SALE_ID)

    assert sale['transactions'] == []
    assert 'partner' not in sale


def test_get_sale_order_partner_not_found(odoo: FakeOdoo) -> None:
    """Si el cliente no existe, el pedido no lo incluye."""
    odoo.respond(
        'sale.order',
        'read',
        [{'id': SALE_ID, 'partner_id': [PARTNER_ID], 'transaction_ids': []}],
    )
    odoo.respond('sale.order.line', 'search_read', [])
    odoo.respond('res.partner', 'read', [])

    sale = SaleOrder(**CREDENTIALS).get_sale_order(SALE_ID)

    assert 'partner' not in sale


def test_get_sale_order_not_found_raises(odoo: FakeOdoo) -> None:
    """Si el pedido no existe, es un error."""
    odoo.respond('sale.order', 'read', [])

    with pytest.raises(ApiException, match=f'ID -> {SALE_ID}'):
        SaleOrder(**CREDENTIALS).get_sale_order(SALE_ID)


def test_get_sale_order_sends_each_option_to_its_model(
    odoo: FakeOdoo,
) -> None:
    """Cada action_data llega a la lectura del modelo que corresponde."""
    odoo.respond(
        'sale.order',
        'read',
        [
            {
                'id': SALE_ID,
                'partner_id': False,
                'company_id': [COMPANY_ID, 'Empresa'],
                'transaction_ids': [],
            }
        ],
    )
    odoo.respond(
        'sale.order.line',
        'search_read',
        [{'product_id': [PRODUCT_ID, 'Producto'], 'tax_id': [TAX_ID]}],
    )
    odoo.respond('product.template', 'read', [{'id': PRODUCT_ID}])
    odoo.respond('account.tax', 'read', [])
    odoo.respond('res.company', 'read', [{'id': COMPANY_ID}])

    sale = SaleOrder(**CREDENTIALS).get_sale_order(
        SALE_ID,
        action_data_sale={'fields': ['sale']},
        action_data_sale_line={'fields': ['line']},
        action_data_product={'fields': ['product']},
        action_data_company={'fields': ['company']},
    )

    # Un impuesto que no existe no se agrega a la línea.
    lines = sale['lines']
    assert isinstance(lines, list)
    assert lines[0] == {
        'product_id': [PRODUCT_ID, 'Producto'],
        'tax_id': [TAX_ID],
        'product': {'id': PRODUCT_ID},
        'taxes': [],
    }
    assert {
        (call.model, call.method): call.kwargs
        for call in odoo.calls
        if call.model != 'account.tax'
    } == {
        ('sale.order', 'read'): {'fields': ['sale']},
        ('sale.order.line', 'search_read'): {'fields': ['line']},
        ('product.template', 'read'): {'fields': ['product']},
        ('res.company', 'read'): {'fields': ['company']},
    }
