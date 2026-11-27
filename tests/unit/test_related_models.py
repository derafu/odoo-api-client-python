"""Tests for the properties that return related models."""

from collections.abc import Callable

import pytest

from odoo_api_client import ApiBase
from odoo_api_client.models.account.move import AccountMove
from odoo_api_client.models.account.move_line import AccountMoveLine
from odoo_api_client.models.account.payment import AccountPayment
from odoo_api_client.models.account.tax import AccountTax
from odoo_api_client.models.helpdesk.helpdesk_team import HelpdeskTeam
from odoo_api_client.models.helpdesk.helpdesk_ticket import HelpdeskTicket
from odoo_api_client.models.ir.attachment import IrAttachment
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
from tests.unit.fake_odoo import (
    CREDENTIALS,
    DATABASE,
    HOST,
    PASSWORD,
    USER,
    FakeOdoo,
)

# Expected authentications: the instance's and the related model's.
AUTHENTICATIONS = 2


def twice[T: ApiBase, R: ApiBase](
    owner: type[T], related: Callable[[T], R]
) -> tuple[R, R]:
    """
    Read a property twice from the same instance.

    :param type owner: Class that has the property.
    :param related: Function that reads the property.
    :return: What the first and the second reads returned.
    :rtype: tuple
    """
    instance = owner(**CREDENTIALS)
    return related(instance), related(instance)


type RelatedCase = tuple[Callable[[], tuple[ApiBase, ApiBase]], type[ApiBase]]

# Property, double read and the class it must return.
RELATED: dict[str, RelatedCase] = {
    'AccountMove.res_user': (
        lambda: twice(AccountMove, lambda move: move.res_user),
        ResUser,
    ),
    'AccountMove.res_partner': (
        lambda: twice(AccountMove, lambda move: move.res_partner),
        ResPartner,
    ),
    'AccountMove.res_company': (
        lambda: twice(AccountMove, lambda move: move.res_company),
        ResCompany,
    ),
    'AccountMove.res_country': (
        lambda: twice(AccountMove, lambda move: move.res_country),
        ResCountry,
    ),
    'AccountMove.account_tax': (
        lambda: twice(AccountMove, lambda move: move.account_tax),
        AccountTax,
    ),
    'AccountMove.account_payment': (
        lambda: twice(AccountMove, lambda move: move.account_payment),
        AccountPayment,
    ),
    'AccountMove.account_move_line': (
        lambda: twice(AccountMove, lambda move: move.account_move_line),
        AccountMoveLine,
    ),
    'AccountMove.product_template': (
        lambda: twice(AccountMove, lambda move: move.product_template),
        ProductTemplate,
    ),
    'AccountMove.mail_message': (
        lambda: twice(AccountMove, lambda move: move.mail_message),
        MailMessage,
    ),
    'SaleOrder.res_partner': (
        lambda: twice(SaleOrder, lambda sale: sale.res_partner),
        ResPartner,
    ),
    'SaleOrder.res_company': (
        lambda: twice(SaleOrder, lambda sale: sale.res_company),
        ResCompany,
    ),
    'SaleOrder.account_tax': (
        lambda: twice(SaleOrder, lambda sale: sale.account_tax),
        AccountTax,
    ),
    'SaleOrder.product_template': (
        lambda: twice(SaleOrder, lambda sale: sale.product_template),
        ProductTemplate,
    ),
    'SaleOrder.sale_order_line': (
        lambda: twice(SaleOrder, lambda sale: sale.sale_order_line),
        SaleOrderLine,
    ),
    'SaleOrder.mail_message': (
        lambda: twice(SaleOrder, lambda sale: sale.mail_message),
        MailMessage,
    ),
    'SaleOrder.payment_transaction': (
        lambda: twice(SaleOrder, lambda sale: sale.payment_transaction),
        PaymentTransaction,
    ),
    'HelpdeskTicket.res_partner': (
        lambda: twice(HelpdeskTicket, lambda ticket: ticket.res_partner),
        ResPartner,
    ),
    'HelpdeskTicket.helpdesk_team': (
        lambda: twice(HelpdeskTicket, lambda ticket: ticket.helpdesk_team),
        HelpdeskTeam,
    ),
    'HelpdeskTicket.mail_alias': (
        lambda: twice(HelpdeskTicket, lambda ticket: ticket.mail_alias),
        MailAlias,
    ),
    'HelpdeskTicket.ir_attachment': (
        lambda: twice(HelpdeskTicket, lambda ticket: ticket.ir_attachment),
        IrAttachment,
    ),
    'MailFollowers.res_user': (
        lambda: twice(MailFollowers, lambda followers: followers.res_user),
        ResUser,
    ),
    'MailFollowers.res_partner': (
        lambda: twice(MailFollowers, lambda followers: followers.res_partner),
        ResPartner,
    ),
    'MailingSubscription.mailing_contact': (
        lambda: twice(
            MailingSubscription,
            lambda subscription: subscription.mailing_contact,
        ),
        MailingContact,
    ),
    'MailingSubscription.optout_reasons': (
        lambda: twice(
            MailingSubscription,
            lambda subscription: subscription.optout_reasons,
        ),
        MailingSubscriptionOptout,
    ),
}


@pytest.mark.parametrize('name', sorted(RELATED))
def test_related_model_is_created_once_with_same_connection(
    odoo: FakeOdoo, name: str
) -> None:
    """
    The related model uses the same connection and is created only once.

    Creating the instance authenticates on Odoo, so reading the property
    again must not authenticate again.
    """
    read_twice, expected_class = RELATED[name]

    first, second = read_twice()

    assert first is second
    assert type(first) is expected_class
    assert (
        first.client.api_host,
        first.client.api_database,
        first.client.api_user,
        first.client.api_password,
    ) == (HOST, DATABASE, USER, PASSWORD)
    assert len(odoo.auth_calls) == AUTHENTICATIONS
