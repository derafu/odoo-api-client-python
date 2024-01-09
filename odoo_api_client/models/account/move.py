#!/usr/bin/python3
# -*- coding: utf-8 -*-

from ...base import OdooApiBase

from .payment import AccountPayment
from .move_line import AccountMoveLine
from .tax import AccountTax
from ..res.partner import ResPartner
from ..res.user import ResUser
from ..res.company import ResCompany
from ..res.country import ResCountry
from ..product.template import ProductTemplate
from ..mail.message import MailMessage

from ...exceptions import OdooApiException


class AccountMove(OdooApiBase):
    """
    Clase para gestionar operaciones de facturación en la API de Odoo.

    Permite manejar facturas y interactuar con modelos relacionados como socios (partners), compañías (companies),
    pagos (payments), líneas de factura (move lines) y plantillas de productos (product templates).

    Atributos:
        res_partner (ResPartner): Instancia de ResPartner para interactuar con el modelo de socios.
        res_company (ResCompany): Instancia de ResCompany para interactuar con el modelo de compañías.
        account_payment (AccountPayment): Instancia de AccountPayment para interactuar con el modelo de pagos.
        account_move_line (AccountMoveLine): Instancia de AccountMoveLine para interactuar con las líneas de factura.
        product_template (ProductTemplate): Instancia de ProductTemplate para interactuar con plantillas de productos.

    Métodos heredados:
        search, search_read, search_count, read, create, write, unlink
    """


    @property
    def res_user(self):
        if not hasattr(self, '_res_user'):
            self._res_user = ResUser(self.api_host, self.api_database, self.api_user, self.api_password)
        return self._res_user

    @property
    def res_partner(self):
        if not hasattr(self, '_res_partner'):
            self._res_partner = ResPartner(self.api_host, self.api_database, self.api_user, self.api_password)
        return self._res_partner

    @property
    def res_company(self):
        if not hasattr(self, '_res_company'):
            self._res_company = ResCompany(self.api_host, self.api_database, self.api_user, self.api_password)
        return self._res_company

    @property
    def res_country(self):
        if not hasattr(self, '_res_country'):
            self._res_country = ResCountry(self.api_host, self.api_database, self.api_user, self.api_password)
        return self._res_country

    @property
    def account_tax(self):
        if not hasattr(self, '_account_tax'):
            self._account_tax = AccountTax(self.api_host, self.api_database, self.api_user, self.api_password)
        return self._account_tax

    @property
    def account_payment(self):
        if not hasattr(self, '_account_payment'):
            self._account_payment = AccountPayment(self.api_host, self.api_database, self.api_user, self.api_password)
        return self._account_payment

    @property
    def account_move_line(self):
        if not hasattr(self, '_account_move_line'):
            self._account_move_line = AccountMoveLine(self.api_host, self.api_database, self.api_user, self.api_password)
        return self._account_move_line

    @property
    def product_template(self):
        if not hasattr(self, '_product_template'):
            self._product_template = ProductTemplate(self.api_host, self.api_database, self.api_user, self.api_password)
        return self._product_template

    @property
    def mail_message(self):
        if not hasattr(self, '_mail_message'):
            self._mail_message = MailMessage(self.api_host, self.api_database, self.api_user, self.api_password)
        return self._mail_message

    def __init__(self, api_host: str, api_database: str, api_user: str, api_password: str):
        """
        Inicializa la clase AccountMove, creando instancias de los modelos relacionados.

        Args:
            api_host (str): Host de la API de Odoo.
            api_database (str): Nombre de la base de datos de Odoo.
            api_user (str): Usuario de la API de Odoo.
            api_password (str): Contraseña del usuario de la API.
        """
        super().__init__(api_host, api_database, api_user, api_password)
        self.model = 'account.move'

    # sección de métodos personalizado de la clase
    def get_account_move(self, account_id, action_data_account={}, action_data_account_line={}, action_data_product = {}, action_data_company = {}, action_data_payment = {}):
        """
        Obtiene una factura completa, incluyendo detalles, información del cliente, de la empresa y pagos asociados.

        Args:
            account_id (int): ID de la factura a obtener.
            action_data_account (dict, opcional): Datos adicionales para la acción en la factura.
            action_data_account_line (dict, opcional): Datos adicionales para la acción en las líneas de la factura.

        Returns:
            dict: Detalles completos de la factura, incluyendo líneas, productos, cliente, empresa y pagos.

        Raises:
            OdooApiException: Si no se encuentra información asociada a la ID proporcionada.
        """
        account = self.read([int(account_id)], action_data_account)
        if not account:
            raise OdooApiException(f'No se encontró información asociada a la ID -> {account_id}')
        account = account[0]

        # Obtener el detalle del documento
        domains_account_line = [['account_id', '=', account['id']]]
        account['lines'] = self.account_move_line.search_read(domains_account_line, action_data = action_data_account_line)

        # obtener información del producto
        for line in account['lines']:
            if line['product_id'] != False:
                product = self.product_template.read([line['product_id'][0]], action_data = action_data_product)
                line['product'] = {}
                if len(product) != 0:
                    line['product'] = product[0]

        # Agregar información del cliente
        if 'partner_id' in account and account['partner_id']:
            partner = self.res_partner.read([account['partner_id'][0]])
            if partner:
                account['partner'] = partner[0]
                if 'parent_id' in partner and partner['parent_id']:
                    domains_parent = [['id', '=', partner['parent_id'][0]]]
                    account['partner']['parent'] = self.res_partner.search_read(domains_parent)[0]

        # Agregar información de la empresa proveedora
        if 'company_id' in account and account['company_id']:
            company = self.res_company.read([account['company_id'][0]], action_data = action_data_company)
            if company:
                account['company'] = company[0]

        # Agregar información del pago
        if 'payment_id' in account and account['payment_id']:
            payment = self.account_payment.read([account['payment_id'][0]], action_data = action_data_payment)
            account['payment'] = payment[0]

        return account
