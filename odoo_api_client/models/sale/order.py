"""Module for managing sales orders in Odoo."""

from ... import (
    ApiBase,
    OdooApiError,
    OdooKwargs,
    OdooParam,
    OdooRecord,
    OdooValue,
    many2one_id,
)
from ..account.tax import AccountTax
from ..mail.message import MailMessage
from ..payment.transaction import PaymentTransaction
from ..product.template import ProductTemplate
from ..res.company import ResCompany
from ..res.partner import ResPartner
from .order_line import SaleOrderLine


class SaleOrder(ApiBase):

    """
    Client for sales orders in Odoo.

    This class extends `ApiBase`, providing functionality specific to
    the `sale.order` model in Odoo. It is used to manage sales orders,
    including creating, querying and manipulating them, as well as
    accessing related details such as order lines and customer and
    company information.

    :param str api_host: API host.
    :param str api_database: API database.
    :param str api_user: API user.
    :param str api_password: API password.
    """

    model = 'sale.order'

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
    def sale_order_line(self) -> SaleOrderLine:
        """SaleOrderLine instance sharing the same connection."""
        if not hasattr(self, '_sale_order_line'):
            self._sale_order_line = SaleOrderLine(
                self.client.api_host,
                self.client.api_database,
                self.client.api_user,
                self.client.api_password,
            )
        return self._sale_order_line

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

    @property
    def payment_transaction(self) -> PaymentTransaction:
        """PaymentTransaction instance sharing the same connection."""
        if not hasattr(self, '_payment_transaction'):
            self._payment_transaction = PaymentTransaction(
                self.client.api_host,
                self.client.api_database,
                self.client.api_user,
                self.client.api_password,
            )
        return self._payment_transaction

    # custom methods of the class
    def get_sale_order(
        self,
        sale_id: int | str,
        action_data_sale: OdooKwargs | None = None,
        action_data_sale_line: OdooKwargs | None = None,
        action_data_product: OdooKwargs | None = None,
        action_data_company: OdooKwargs | None = None,
    ) -> OdooRecord:
        """
        Get a sales order by ID.

        Includes additional details such as the order lines and the
        product information.

        :param int sale_id: ID of the sales order.
        :param dict action_data_sale: Additional data for the action on
            the sales order (optional).
        :param dict action_data_sale_line: Additional data for the
            sales order lines (optional).
        :param dict action_data_product: Additional data for the
            products (optional).
        :param dict action_data_company: Additional data for the
            company (optional).
        :return: Dictionary with the detailed information of the sales
            order.
        :rtype: OdooRecord
        :raises OdooApiError: If no information is found for the given
            ID.
        """
        if action_data_sale is None:
            action_data_sale = {}
        if action_data_sale_line is None:
            action_data_sale_line = {}
        if action_data_product is None:
            action_data_product = {}
        if action_data_company is None:
            action_data_company = {}
        sales = self.read([int(sale_id)], action_data=action_data_sale)
        if not sales:
            raise OdooApiError(
                f'No se encontro información asocidada a la ID -> {sale_id}'
            )
        sale = sales[0]

        # get the document lines
        domains_sale_line = [['order_id', '=', sale['id']]]
        lines = self.sale_order_line.search_read(
            domains_sale_line, action_data=action_data_sale_line
        )
        sale['lines'] = list[OdooValue](lines)

        # get the product information
        for line in lines:
            product_id = many2one_id(line['product_id'])
            if product_id is not None:
                product = self.product_template.read(
                    [product_id], action_data=action_data_product
                )
                line['product'] = {}
                if product:
                    line['product'] = product[0]
            taxes: list[OdooValue] = []
            line['taxes'] = taxes
            tax_ids = line['tax_id']
            if isinstance(tax_ids, list):
                for tax_id in tax_ids:
                    tax = self.account_tax.read([tax_id])
                    if tax:
                        taxes.append(tax[0])

        # Add the customer information
        partner_id = many2one_id(sale.get('partner_id'))
        if partner_id is not None:
            partner = self.res_partner.read([partner_id])
            if partner:
                sale['partner'] = partner[0]
                parent_id = many2one_id(partner[0].get('parent_id'))
                if parent_id is not None:
                    parent = self.res_partner.read([parent_id])
                    if parent:
                        sale['partner'] = parent[0]

        # get the supplier company information
        company_id = many2one_id(sale.get('company_id'))
        if company_id is not None:
            company = self.res_company.read(
                [company_id], action_data=action_data_company
            )
            if company:
                sale['company'] = company[0]
        transactions: list[OdooValue] = []
        sale['transactions'] = transactions
        # add the payment information
        transaction_ids = sale['transaction_ids']
        if isinstance(transaction_ids, list):
            for transaction_id in transaction_ids:
                domains_transaction: list[list[OdooParam]] = [
                    ['id', '=', transaction_id],
                    ['state', '=', 'done'],
                ]
                transaction = self.payment_transaction.search_read(
                    domains_transaction
                )
                if transaction:
                    transactions.append(transaction[0])
        return sale
