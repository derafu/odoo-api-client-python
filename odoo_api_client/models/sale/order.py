#
# Odoo: Cliente de API en Python.
# Copyright (C) Dinn Odoo <https://www.dinnodoo.com>
#

"""Módulo para gestión de pedidos de venta en Odoo."""

from ... import ApiBase, ApiException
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
    def res_partner(self):
        if not hasattr(self, '_res_partner'):
            self._res_partner = ResPartner(
                self.client.api_host, self.client.api_database,
                self.client.api_user, self.client.api_password
            )
        return self._res_partner

    @property
    def res_company(self):
        if not hasattr(self, '_res_company'):
            self._res_company = ResCompany(
                self.client.api_host, self.client.api_database,
                self.client.api_user, self.client.api_password
            )
        return self._res_company

    @property
    def account_tax(self):
        if not hasattr(self, '_account_tax'):
            self._account_tax = AccountTax(
                self.client.api_host, self.client.api_database,
                self.client.api_user, self.client.api_password
            )
        return self._account_tax

    @property
    def product_template(self):
        if not hasattr(self, '_product_template'):
            self._product_template = ProductTemplate(
                self.client.api_host, self.client.api_database,
                self.client.api_user, self.client.api_password
            )
        return self._product_template

    @property
    def sale_order_line(self):
        if not hasattr(self, '_sale_order_line'):
            self._sale_order_line = SaleOrderLine(
                self.client.api_host, self.client.api_database,
                self.client.api_user, self.client.api_password
            )
        return self._sale_order_line

    @property
    def mail_message(self):
        if not hasattr(self, '_mail_message'):
            self._mail_message = MailMessage(
                self.client.api_host, self.client.api_database,
                self.client.api_user, self.client.api_password
            )
        return self._mail_message

    @property
    def payment_transaction(self):
        if not hasattr(self, '_payment_transaction'):
            self._payment_transaction = PaymentTransaction(
                self.client.api_host, self.client.api_database,
                self.client.api_user, self.client.api_password
            )
        return self._payment_transaction

    # sección de métodos personalizado de la clase
    def get_sale_order(
        self, sale_id, action_data_sale = None,
        action_data_sale_line = None, action_data_product = None,
        action_data_company = None
    ):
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
        sale = self.read([int(sale_id)], action_data = action_data_sale)
        if not sale:
            raise ApiException(
                'No se encontro información asocidada a la ID -> '
                '%(sale_id)s' % {'sale_id': sale_id}
            )
        sale = sale[0]

        # obtener el detalle del documento
        domains_sale_line = [['order_id', '=', sale['id']]]
        sale['lines'] = self.sale_order_line.search_read(
            domains_sale_line, action_data = action_data_sale_line
        )

        # obtener información del producto
        for line in sale['lines']:
            if line['product_id']:
                product = self.product_template.read(
                    [line['product_id'][0]],
                    action_data = action_data_product
                )
                line['product'] = {}
                if product:
                    line['product'] = product[0]
            line['taxes'] = []
            if line['tax_id'] and len(line['tax_id']) != 0:
                for tax_id in line['tax_id']:
                    tax = self.account_tax.read([tax_id])
                    if tax:
                        line['taxes'].append(tax[0])

        # Agrega información del cliente
        if sale.get('partner_id'):
            partner = self.res_partner.read([sale['partner_id'][0]])
            if partner:
                sale['partner'] = partner[0]
                if ('parent_id' in sale['partner']
                        and sale['partner']['parent_id']
                        and sale['partner']['parent_id'] is not None):
                    sale['partner'] = self.res_partner.read(
                        [sale['partner']['parent_id'][0]]
                    )[0]

        # obtener información de la empresa proveedora
        if sale.get('company_id'):
            company = self.res_company.read(
                [sale['company_id'][0]],
                action_data = action_data_company
            )
            if company:
                sale['company'] = company[0]
        sale['transactions'] = []
        # agregar información de pagos
        for transaction_id in sale['transaction_ids']:
            domains_sale_line = [
                ['id', '=', transaction_id], ['state', '=', 'done']
            ]
            transaction = self.payment_transaction.search_read(
                domains_sale_line
            )
            if transaction:
                sale['transactions'].append(transaction[0])
        return sale
