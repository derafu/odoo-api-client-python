#
# Odoo: Cliente de API en Python.
# Copyright (C) Dinn Odoo <https://www.dinnodoo.com>
#

"""Módulo para gestión de movimientos contables en Odoo."""

from ... import ApiBase, ApiException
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
    Clase para interactuar con movimientos contables en Odoo.

    Esta clase extiende de `ApiBase`, proporcionando métodos
    específicos para operar con el modelo `account.move` en Odoo.
    Además, incluye propiedades para interactuar con otros modelos
    relevantes como `AccountPayment`, `AccountMoveLine`,
    `AccountTax`, etc.

    :param str api_host: Host de la API. Se obtiene de la clase
        base.
    :param str api_database: Base de datos de la API. Se obtiene de
        la clase base.
    :param str api_user: Usuario de la API. Se obtiene de la clase
        base.
    :param str api_password: Contraseña de la API. Se obtiene de la
        clase base.
    """

    model = 'account.move'

    @property
    def res_user(self):
        if not hasattr(self, '_res_user'):
            self._res_user = ResUser(
                self.client.api_host, self.client.api_database,
                self.client.api_user, self.client.api_password
            )
        return self._res_user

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
    def res_country(self):
        if not hasattr(self, '_res_country'):
            self._res_country = ResCountry(
                self.client.api_host, self.client.api_database,
                self.client.api_user, self.client.api_password
            )
        return self._res_country

    @property
    def account_tax(self):
        if not hasattr(self, '_account_tax'):
            self._account_tax = AccountTax(
                self.client.api_host, self.client.api_database,
                self.client.api_user, self.client.api_password
            )
        return self._account_tax

    @property
    def account_payment(self):
        if not hasattr(self, '_account_payment'):
            self._account_payment = AccountPayment(
                self.client.api_host, self.client.api_database,
                self.client.api_user, self.client.api_password
            )
        return self._account_payment

    @property
    def account_move_line(self):
        if not hasattr(self, '_account_move_line'):
            self._account_move_line = AccountMoveLine(
                self.client.api_host, self.client.api_database,
                self.client.api_user, self.client.api_password
            )
        return self._account_move_line

    @property
    def product_template(self):
        if not hasattr(self, '_product_template'):
            self._product_template = ProductTemplate(
                self.client.api_host, self.client.api_database,
                self.client.api_user, self.client.api_password
            )
        return self._product_template

    @property
    def mail_message(self):
        if not hasattr(self, '_mail_message'):
            self._mail_message = MailMessage(
                self.client.api_host, self.client.api_database,
                self.client.api_user, self.client.api_password
            )
        return self._mail_message

    # sección de métodos personalizado de la clase
    def get_account_move(
        self,
        account_id,
        action_data_account = None,
        action_data_account_line = None,
        action_data_product = None,
        action_data_company = None,
        action_data_payment = None,
    ):
        """
        Obtiene información de un movimiento contable.

        Incluye líneas, productos, cliente, empresa y pagos asociados.

        :param int account_id: ID del movimiento contable.
        :param dict action_data_account: Datos adicionales para la
            acción en el movimiento contable (opcional).
        :param dict action_data_account_line: Datos adicionales para
            las líneas del movimiento contable (opcional).
        :param dict action_data_product: Datos adicionales para la
            acción en los productos asociados (opcional).
        :param dict action_data_company: Datos adicionales para la
            acción en la empresa asociada (opcional).
        :param dict action_data_payment: Datos adicionales para la
            acción en el pago asociado (opcional).
        :return: Diccionario con la información detallada del
            movimiento contable.
        :raises ApiException: Si no se encuentra información asociada
            a la ID proporcionada.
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
        account = self.read([int(account_id)], action_data_account)
        if not account:
            raise ApiException(
                f'No se encontró información asociada a la ID -> '
                f'{account_id}'
            )
        account = account[0]

        # Obtener el detalle del documento
        domains_account_line = [['move_id', '=', account['id']]]
        account['lines'] = self.account_move_line.search_read(
            domains_account_line,
            action_data = action_data_account_line
        )

        # obtener información del producto
        for line in account['lines']:
            if line['product_id']:
                product = self.product_template.read(
                    [line['product_id'][0]],
                    action_data = action_data_product
                )
                line['product'] = {}
                if len(product) != 0:
                    line['product'] = product[0]
            line['taxes'] = []
            if line['tax_ids'] and len(line['tax_ids']) != 0:
                for tax_id in line['tax_ids']:
                    tax = self.account_tax.read([tax_id])
                    if tax:
                        line['taxes'].append(tax[0])

        # Agregar información del cliente
        if account.get('partner_id'):
            partner = self.res_partner.read([account['partner_id'][0]])
            if partner:
                account['partner'] = partner[0]
                if account['partner'].get('parent_id'):
                    domains_parent = [
                        ['id', '=', account['partner']['parent_id'][0]]
                    ]
                    account['partner']['parent'] = (
                        self.res_partner.search_read(domains_parent)[0]
                    )

        # Agregar información de la empresa proveedora
        if account.get('company_id'):
            company = self.res_company.read(
                [account['company_id'][0]],
                action_data = action_data_company
            )
            if company:
                account['company'] = company[0]

        # Agregar información del pago
        if account.get('payment_id'):
            payment = self.account_payment.read(
                [account['payment_id'][0]],
                action_data = action_data_payment
            )
            account['payment'] = payment[0]

        return account
