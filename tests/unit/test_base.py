#
# Odoo: Cliente de API en Python - Pruebas.
# Copyright (C) Dinn Odoo <https://www.dinnodoo.com>
#

"""Pruebas de ApiBase y del modelo de Odoo de cada clase."""

from collections.abc import Callable

import pytest

from odoo_api_client import ApiBase, ApiException, OdooValue
from odoo_api_client.models.account.move import AccountMove
from odoo_api_client.models.account.move_line import AccountMoveLine
from odoo_api_client.models.account.move_send import AccountMoveSend
from odoo_api_client.models.account.payment import AccountPayment
from odoo_api_client.models.account.tax import AccountTax
from odoo_api_client.models.helpdesk.helpdesk_team import HelpdeskTeam
from odoo_api_client.models.helpdesk.helpdesk_ticket import HelpdeskTicket
from odoo_api_client.models.ir.attachment import IrAttachment
from odoo_api_client.models.l10n_cl.account.invoice_reference import (
    L10nClAccountInoiceReference,
)
from odoo_api_client.models.l10n_latam.document.type import (
    L10nLatamDocumentType,
)
from odoo_api_client.models.l10n_latam.identification.type import (
    L10nLatamIdentificationType,
)
from odoo_api_client.models.mail.alias import MailAlias
from odoo_api_client.models.mail.followers import MailFollowers
from odoo_api_client.models.mail.message import MailMessage
from odoo_api_client.models.mailing.contact import MailingContact
from odoo_api_client.models.mailing.optout import MailingSubscriptionOptout
from odoo_api_client.models.mailing.subscription import MailingSubscription
from odoo_api_client.models.payment.transaction import PaymentTransaction
from odoo_api_client.models.product.template import ProductTemplate
from odoo_api_client.models.res.company import ResCompany
from odoo_api_client.models.res.country import ResCountry
from odoo_api_client.models.res.partner import ResPartner
from odoo_api_client.models.res.user import ResUser
from odoo_api_client.models.sale.order import SaleOrder
from odoo_api_client.models.sale.order_line import SaleOrderLine
from tests.unit.fake_odoo import CREDENTIALS, FakeOdoo

MODEL = 'res.partner'
PARTNER_ID = 5
PARTNER_COUNT = 3

# Cada método público de ApiBase, llamado con argumentos válidos.
BASE_CALLS: dict[str, Callable[[ApiBase], object]] = {
    'search': lambda base: base.search([['id', '>', 0]]),
    'search_read': lambda base: base.search_read([['id', '>', 0]]),
    'search_count': lambda base: base.search_count([['id', '>', 0]]),
    'read': lambda base: base.read([PARTNER_ID]),
    'create': lambda base: base.create([{'name': 'Cliente'}]),
    'write': lambda base: base.write([PARTNER_ID], {'name': 'Nuevo'}),
    'unlink': lambda base: base.unlink([PARTNER_ID]),
    'action_method': lambda base: base.action_method('copy', [PARTNER_ID]),
}


@pytest.mark.usefixtures('odoo')
@pytest.mark.parametrize('method', sorted(BASE_CALLS))
def test_methods_without_model_raise(method: str) -> None:
    """Sin modelo definido no se envía ninguna solicitud."""
    base = ApiBase(**CREDENTIALS)

    with pytest.raises(ApiException, match='El modelo no está definido'):
        BASE_CALLS[method](base)


@pytest.mark.parametrize(
    ('method', 'response', 'expected'),
    [
        ('search', [PARTNER_ID], [PARTNER_ID]),
        ('search_read', [{'id': PARTNER_ID}], [{'id': PARTNER_ID}]),
        ('search_count', PARTNER_COUNT, PARTNER_COUNT),
        ('read', [{'id': PARTNER_ID}], [{'id': PARTNER_ID}]),
        ('create', PARTNER_ID, PARTNER_ID),
        ('write', True, True),
        ('unlink', True, True),
    ],
)
def test_methods_return_odoo_response(
    odoo: FakeOdoo, method: str, response: OdooValue, expected: object
) -> None:
    """Cada método entrega la respuesta de Odoo del tipo esperado."""
    odoo.respond(MODEL, method, response)

    assert BASE_CALLS[method](ResPartner(**CREDENTIALS)) == expected
    assert [call.method for call in odoo.calls] == [method]


@pytest.mark.parametrize(
    ('method', 'response'),
    [
        ('search', [PARTNER_ID, 'Cliente']),
        ('search', {'id': PARTNER_ID}),
        ('search_read', [PARTNER_ID]),
        ('read', False),
        ('search_count', True),
        ('search_count', [PARTNER_COUNT]),
        ('create', [PARTNER_ID]),
        ('write', 1),
        ('unlink', None),
    ],
)
def test_methods_with_unexpected_response_raise(
    odoo: FakeOdoo, method: str, response: OdooValue
) -> None:
    """Una respuesta de otro tipo es un error, no un dato a usar."""
    odoo.respond(MODEL, method, response)

    with pytest.raises(ApiException, match=f"inesperada para '{method}'"):
        BASE_CALLS[method](ResPartner(**CREDENTIALS))


def test_search_read_sends_domains_and_options(odoo: FakeOdoo) -> None:
    """Los dominios y las opciones llegan a Odoo sin cambios."""
    odoo.respond(MODEL, 'search_read', [])

    ResPartner(**CREDENTIALS).search_read(
        [['email', '=', 'a@example.com']],
        action_data={'fields': ['id'], 'limit': 1},
    )

    [call] = odoo.calls
    assert call.args == [[['email', '=', 'a@example.com']]]
    assert call.kwargs == {'fields': ['id'], 'limit': 1}


def test_action_method_returns_odoo_response(odoo: FakeOdoo) -> None:
    """Una acción personalizada entrega la respuesta de Odoo tal cual."""
    odoo.respond(MODEL, 'name_get', [[PARTNER_ID, 'Cliente']])

    result = ResPartner(**CREDENTIALS).action_method('name_get', [PARTNER_ID])

    assert result == [[PARTNER_ID, 'Cliente']]


@pytest.mark.parametrize(
    ('model_class', 'model'),
    [
        (AccountMove, 'account.move'),
        (AccountMoveLine, 'account.move.line'),
        (AccountMoveSend, 'account.move.send'),
        (AccountPayment, 'account.payment'),
        (AccountTax, 'account.tax'),
        (HelpdeskTeam, 'helpdesk.team'),
        (HelpdeskTicket, 'helpdesk.ticket'),
        (IrAttachment, 'ir.attachment'),
        (L10nClAccountInoiceReference, 'l10n_cl.account.invoice.reference'),
        (L10nLatamDocumentType, 'l10n_latam.document.type'),
        (L10nLatamIdentificationType, 'l10n_latam.identification.type'),
        (MailAlias, 'mail.alias'),
        (MailFollowers, 'mail.followers'),
        (MailMessage, 'mail.message'),
        (MailingContact, 'mailing.contact'),
        (MailingSubscription, 'mailing.subscription'),
        (MailingSubscriptionOptout, 'mailing.subscription.optout'),
        (PaymentTransaction, 'payment.transaction'),
        (ProductTemplate, 'product.template'),
        (ResCompany, 'res.company'),
        (ResCountry, 'res.country'),
        (ResPartner, 'res.partner'),
        (ResUser, 'res.users'),
        (SaleOrder, 'sale.order'),
        (SaleOrderLine, 'sale.order.line'),
    ],
)
def test_models_request_their_odoo_model(
    odoo: FakeOdoo, model_class: type[ApiBase], model: str
) -> None:
    """Cada clase consulta el modelo de Odoo que le corresponde."""
    odoo.respond(model, 'search', [])

    model_class(**CREDENTIALS).search([['id', '>', 0]])

    assert [call.model for call in odoo.calls] == [model]
