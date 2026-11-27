"""Module for managing journal entries in Odoo."""

from ... import (
    ApiBase,
    OdooApiError,
    OdooKwargs,
    OdooParam,
    OdooRecord,
    OdooValue,
    many2one_id,
)
from ..mail.message import MailMessage
from ..product.template import ProductTemplate
from ..res.company import ResCompany
from ..res.country import ResCountry
from ..res.partner import ResPartner
from ..res.user import ResUser
from .move_line import AccountMoveLine
from .payment import AccountPayment
from .tax import AccountTax


class AccountMove(ApiBase):

    """
    Client for journal entries in Odoo.

    This class extends `ApiBase`, providing methods specific to the
    `account.move` model in Odoo. It also includes properties for
    working with other relevant models such as `AccountPayment`,
    `AccountMoveLine`, `AccountTax`, etc.

    :param str api_host: API host. Inherited from the base class.
    :param str api_database: API database. Inherited from the base
        class.
    :param str api_user: API user. Inherited from the base class.
    :param str api_password: API password. Inherited from the base
        class.
    """

    model = 'account.move'

    @property
    def res_user(self) -> ResUser:
        """ResUser instance sharing the same connection."""
        if not hasattr(self, '_res_user'):
            self._res_user = ResUser(
                self.client.api_host,
                self.client.api_database,
                self.client.api_user,
                self.client.api_password,
            )
        return self._res_user

    @property
    def res_partner(self) -> ResPartner:
        """ResPartner instance sharing the same connection."""
        if not hasattr(self, '_res_partner'):
            self._res_partner = ResPartner(
                self.client.api_host,
                self.client.api_database,
                self.client.api_user,
                self.client.api_password,
            )
        return self._res_partner

    @property
    def res_company(self) -> ResCompany:
        """ResCompany instance sharing the same connection."""
        if not hasattr(self, '_res_company'):
            self._res_company = ResCompany(
                self.client.api_host,
                self.client.api_database,
                self.client.api_user,
                self.client.api_password,
            )
        return self._res_company

    @property
    def res_country(self) -> ResCountry:
        """ResCountry instance sharing the same connection."""
        if not hasattr(self, '_res_country'):
            self._res_country = ResCountry(
                self.client.api_host,
                self.client.api_database,
                self.client.api_user,
                self.client.api_password,
            )
        return self._res_country

    @property
    def account_tax(self) -> AccountTax:
        """AccountTax instance sharing the same connection."""
        if not hasattr(self, '_account_tax'):
            self._account_tax = AccountTax(
                self.client.api_host,
                self.client.api_database,
                self.client.api_user,
                self.client.api_password,
            )
        return self._account_tax

    @property
    def account_payment(self) -> AccountPayment:
        """AccountPayment instance sharing the same connection."""
        if not hasattr(self, '_account_payment'):
            self._account_payment = AccountPayment(
                self.client.api_host,
                self.client.api_database,
                self.client.api_user,
                self.client.api_password,
            )
        return self._account_payment

    @property
    def account_move_line(self) -> AccountMoveLine:
        """AccountMoveLine instance sharing the same connection."""
        if not hasattr(self, '_account_move_line'):
            self._account_move_line = AccountMoveLine(
                self.client.api_host,
                self.client.api_database,
                self.client.api_user,
                self.client.api_password,
            )
        return self._account_move_line

    @property
    def product_template(self) -> ProductTemplate:
        """ProductTemplate instance sharing the same connection."""
        if not hasattr(self, '_product_template'):
            self._product_template = ProductTemplate(
                self.client.api_host,
                self.client.api_database,
                self.client.api_user,
                self.client.api_password,
            )
        return self._product_template

    @property
    def mail_message(self) -> MailMessage:
        """MailMessage instance sharing the same connection."""
        if not hasattr(self, '_mail_message'):
            self._mail_message = MailMessage(
                self.client.api_host,
                self.client.api_database,
                self.client.api_user,
                self.client.api_password,
            )
        return self._mail_message

    # custom methods of the class
    def get_account_move(
        self,
        account_id: int | str,
        action_data_account: OdooKwargs | None = None,
        action_data_account_line: OdooKwargs | None = None,
        action_data_product: OdooKwargs | None = None,
        action_data_company: OdooKwargs | None = None,
        action_data_payment: OdooKwargs | None = None,
    ) -> OdooRecord:
        """
        Get the information of a journal entry.

        Includes the related lines, products, customer, company and
        payments.

        :param int account_id: ID of the journal entry.
        :param dict action_data_account: Additional data for the action
            on the journal entry (optional).
        :param dict action_data_account_line: Additional data for the
            journal entry lines (optional).
        :param dict action_data_product: Additional data for the action
            on the related products (optional).
        :param dict action_data_company: Additional data for the action
            on the related company (optional).
        :param dict action_data_payment: Additional data for the action
            on the related payment (optional).
        :return: Dictionary with the detailed information of the
            journal entry.
        :rtype: OdooRecord
        :raises OdooApiError: If no information is found for the given
            ID.
        """
        if action_data_account is None:
            action_data_account = {}
        if action_data_account_line is None:
            action_data_account_line = {}
        if action_data_product is None:
            action_data_product = {}
        if action_data_company is None:
            action_data_company = {}
        if action_data_payment is None:
            action_data_payment = {}
        accounts = self.read([int(account_id)], action_data_account)
        if not accounts:
            raise OdooApiError(
                f'No se encontró información asociada a la ID -> {account_id}'
            )
        account = accounts[0]

        # Get the document lines
        domains_account_line = [['move_id', '=', account['id']]]
        lines = self.account_move_line.search_read(
            domains_account_line, action_data=action_data_account_line
        )
        account['lines'] = list[OdooValue](lines)

        # get the product information
        for line in lines:
            product_id = many2one_id(line['product_id'])
            if product_id is not None:
                product = self.product_template.read(
                    [product_id], action_data=action_data_product
                )
                line['product'] = {}
                if len(product) != 0:
                    line['product'] = product[0]
            taxes: list[OdooValue] = []
            line['taxes'] = taxes
            tax_ids = line['tax_ids']
            if isinstance(tax_ids, list):
                for tax_id in tax_ids:
                    tax = self.account_tax.read([tax_id])
                    if tax:
                        taxes.append(tax[0])

        # Add the customer information
        partner_id = many2one_id(account.get('partner_id'))
        if partner_id is not None:
            partner = self.res_partner.read([partner_id])
            if partner:
                account['partner'] = partner[0]
                parent_id = many2one_id(partner[0].get('parent_id'))
                if parent_id is not None:
                    domains_parent: list[list[OdooParam]] = [
                        ['id', '=', parent_id]
                    ]
                    parent = self.res_partner.search_read(domains_parent)
                    if parent:
                        partner[0]['parent'] = parent[0]

        # Add the supplier company information
        company_id = many2one_id(account.get('company_id'))
        if company_id is not None:
            company = self.res_company.read(
                [company_id], action_data=action_data_company
            )
            if company:
                account['company'] = company[0]

        # Add the payment information
        payment_id = many2one_id(account.get('payment_id'))
        if payment_id is not None:
            payment = self.account_payment.read(
                [payment_id], action_data=action_data_payment
            )
            if payment:
                account['payment'] = payment[0]

        return account
