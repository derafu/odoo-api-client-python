#
# Odoo: Cliente de API en Python.
# Copyright (C) Dinn Odoo <https://www.dinnodoo.com>
#

"""Módulo para gestión de movimientos contables en Odoo."""

from ... import (
    ApiBase,
    ApiException,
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
    def res_user(self) -> ResUser:
        """Instancia de ResUser con la misma conexión."""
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
    def res_country(self) -> ResCountry:
        """Instancia de ResCountry con la misma conexión."""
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
    def account_payment(self) -> AccountPayment:
        """Instancia de AccountPayment con la misma conexión."""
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
        """Instancia de AccountMoveLine con la misma conexión."""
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

    # sección de métodos personalizado de la clase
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
        :rtype: OdooRecord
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
        accounts = self.read([int(account_id)], action_data_account)
        if not accounts:
            raise ApiException(
                f'No se encontró información asociada a la ID -> {account_id}'
            )
        account = accounts[0]

        # Obtener el detalle del documento
        domains_account_line = [['move_id', '=', account['id']]]
        lines = self.account_move_line.search_read(
            domains_account_line, action_data=action_data_account_line
        )
        account['lines'] = list[OdooValue](lines)

        # obtener información del producto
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

        # Agregar información del cliente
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

        # Agregar información de la empresa proveedora
        company_id = many2one_id(account.get('company_id'))
        if company_id is not None:
            company = self.res_company.read(
                [company_id], action_data=action_data_company
            )
            if company:
                account['company'] = company[0]

        # Agregar información del pago
        payment_id = many2one_id(account.get('payment_id'))
        if payment_id is not None:
            payment = self.account_payment.read(
                [payment_id], action_data=action_data_payment
            )
            if payment:
                account['payment'] = payment[0]

        return account
