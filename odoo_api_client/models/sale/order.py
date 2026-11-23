#
# Odoo: Cliente de API en Python.
# Copyright (C) Dinn Odoo <https://www.dinnodoo.com>
#

"""Módulo para gestión de pedidos de venta en Odoo."""

from ... import (
    ApiBase,
    ApiException,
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
    Clase para interactuar con pedidos de venta en Odoo.

    Esta clase extiende `ApiBase`, proporcionando funcionalidades
    específicas para operar con el modelo `sale.order` en Odoo. Se
    utiliza para gestionar pedidos de venta, incluyendo la creación,
    consulta y manipulación de estos pedidos, así como el acceso a
    detalles relacionados como líneas de pedido, información de
    clientes y empresas.

    :param str api_host: Host de la API.
    :param str api_database: Base de datos de la API.
    :param str api_user: Usuario de la API.
    :param str api_password: Contraseña de la API.
    """

    model = 'sale.order'

    @property
    def res_partner(self) -> ResPartner:
        """Instancia de ResPartner con la misma conexión."""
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
        """Instancia de ResCompany con la misma conexión."""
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
        """Instancia de AccountTax con la misma conexión."""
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
        """Instancia de ProductTemplate con la misma conexión."""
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
        """Instancia de SaleOrderLine con la misma conexión."""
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
        """Instancia de MailMessage con la misma conexión."""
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
        """Instancia de PaymentTransaction con la misma conexión."""
        if not hasattr(self, '_payment_transaction'):
            self._payment_transaction = PaymentTransaction(
                self.client.api_host,
                self.client.api_database,
                self.client.api_user,
                self.client.api_password,
            )
        return self._payment_transaction

    # sección de métodos personalizado de la clase
    def get_sale_order(
        self,
        sale_id: int | str,
        action_data_sale: OdooKwargs | None = None,
        action_data_sale_line: OdooKwargs | None = None,
        action_data_product: OdooKwargs | None = None,
        action_data_company: OdooKwargs | None = None,
    ) -> OdooRecord:
        """
        Obtiene un pedido de venta por ID.

        Incluye detalles adicionales como líneas de pedido e
        información de productos.

        :param int sale_id: ID del pedido de venta.
        :param dict action_data_sale: Datos adicionales para la
            acción en el pedido de venta (opcional).
        :param dict action_data_sale_line: Datos adicionales para las
            líneas del pedido de venta (opcional).
        :param dict action_data_product: Datos adicionales para los
            productos (opcional).
        :param dict action_data_company: Datos adicionales para la
            empresa (opcional).
        :return: Diccionario con la información detallada del pedido
            de venta.
        :rtype: OdooRecord
        :raises ApiException: Si no se encuentra información asociada
            al ID proporcionado.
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
            raise ApiException(
                f'No se encontro información asocidada a la ID -> {sale_id}'
            )
        sale = sales[0]

        # obtener el detalle del documento
        domains_sale_line = [['order_id', '=', sale['id']]]
        lines = self.sale_order_line.search_read(
            domains_sale_line, action_data=action_data_sale_line
        )
        sale['lines'] = list[OdooValue](lines)

        # obtener información del producto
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

        # Agrega información del cliente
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

        # obtener información de la empresa proveedora
        company_id = many2one_id(sale.get('company_id'))
        if company_id is not None:
            company = self.res_company.read(
                [company_id], action_data=action_data_company
            )
            if company:
                sale['company'] = company[0]
        transactions: list[OdooValue] = []
        sale['transactions'] = transactions
        # agregar información de pagos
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
