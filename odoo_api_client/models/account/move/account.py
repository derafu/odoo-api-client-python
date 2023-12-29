#!/usr/bin/python3
# -*- coding: utf-8 -*-

from ....base import OdooApiBase
from ...res.partner import Partner
from ...res.company import Company
from ..payment.payment import Payment

from ....exceptions import OdooApiException

class Account(OdooApiBase):
    """
    Clase para gestionar las operaciones de facturación en la API de Odoo.
    Permite manejar facturas así como interactuar con modelos relacionados como socios y compañías.

    Atributos:
        partner (Partner): Instancia de Partner para interactuar con el modelo de socios.
        company (Company): Instancia de Company para interactuar con el modelo de compañías.
        payment (Payment): Instancia de Payment para interactuar con el modelo de pagos.
    """

    _model_account = 'account.move'
    _model_account_line = 'account.move.line'

    def __init__(self, api_host: str, api_database: str, api_user: str, api_password: str):
        """
        Inicializa la clase Account, creando instancias de Partner, Company y Payment.
        """
        super().__init__(api_host, api_database, api_user, api_password)
        self.partner = Partner(self.api_host, self.api_database, self.api_user, self.api_password)
        self.company = Company(self.api_host, self.api_database, self.api_user, self.api_password)
        self.payment = Payment(self.api_host, self.api_database, self.api_user, self.api_password)

    # Métodos para el manejo del encabezado de la orden
    def search_account(self, domains, action_data={}):
        """
        Busca órdenes de facturación basado en un filtro de dominio.

        Args:
            domains (list): Lista de criterios de filtro.
            action_data (dict, opcional): Datos adicionales para la acción.

        Returns:
            list: Identificadores de órdenes que coinciden con el filtro.
        """
        return self.api_client.client_execute_kw(self._model_account, 'search', domains, action_data)

    def search_read_account(self, domains, action_data={}):
        """
        Realiza una búsqueda y lectura de órdenes de facturación.

        Args:
            domains (list): Lista de criterios de filtro.
            action_data (dict, opcional): Datos adicionales para la acción, como campos específicos para recuperar.

        Returns:
            list: Datos de los registros que coinciden con el filtro.
        """
        return self.api_client.client_execute_kw(self._model_account, 'search_read', domains, action_data)

    def search_count_account(self, domains, action_data={}):
        """
        Cuenta el número de órdenes de facturación que coinciden con un filtro de búsqueda.

        Args:
            domains (list): Lista de criterios de filtro.

        Returns:
            int: Número de registros que coinciden con el filtro.
        """
        return self.api_client.client_execute_kw(self._model_account, 'search_count', domains, action_data)

    def read_account(self, domains, action_data={}):
        """
        Obtiene los datos de órdenes de facturación específicas por ID.

        Args:
            domains (list): Lista de IDs de las órdenes.
            action_data (dict, opcional): Campos específicos para recuperar.

        Returns:
            list: Datos de las órdenes especificadas.
        """
        return self.api_client.client_execute_kw(self._model_account, 'read', domains, action_data)

    def create_account(self, domains, action_data):
        """
        Crea una nueva orden de facturación.

        Args:
            domains (list): No se utiliza en este método, pero se mantiene por consistencia.
            action_data (dict): Datos para inicializar la orden.

        Returns:
            int: ID de la orden creada.
        """
        return self.api_client.client_execute_kw(self._model_account, 'create', domains, action_data)

    def write_account(self, domains, action_data):
        """
        Actualiza una o más órdenes de facturación.

        Args:
            domains (list): IDs de las órdenes a actualizar.
            action_data (dict): Campos y valores a actualizar.

        Returns:
            bool: Verdadero si la operación fue exitosa.
        """
        return self.api_client.client_execute_kw(self._model_account, 'write', domains, action_data)

    def unlink_account(self, domains, action_data={}):
        """
        Elimina órdenes de facturación.

        Args:
            domains (list): IDs de las órdenes a eliminar.

        Returns:
            bool: Verdadero si la operación fue exitosa.
        """
        return self.api_client.client_execute_kw(self._model_account, 'unlink', domains, action_data)

    # Métodos para el manejo de detalles de la orden
    def search_account_line(self, domains, action_data={}):
        """
        Busca líneas de órdenes de facturación basado en un filtro de dominio.

        Args:
            domains (list): Lista de criterios de filtro.

        Returns:
            list: Identificadores de líneas de órdenes que coinciden con el filtro.
        """
        return self.api_client.client_execute_kw(self._model_account_line, 'search', domains, action_data)

    def search_read_account_line(self, domains, action_data={}):
        """
        Realiza una búsqueda y lectura de líneas de órdenes de facturación.

        Args:
            domains (list): Lista de criterios de filtro.
            action_data (dict, opcional): Datos adicionales para la acción, como campos específicos para recuperar.

        Returns:
            list: Datos de los registros que coinciden con el filtro.
        """
        return self.api_client.client_execute_kw(self._model_account_line, 'search_read', domains, action_data)

    def search_count_account_line(self, domains, action_data={}):
        """
        Cuenta el número de líneas de órdenes de facturación que coinciden con un filtro de búsqueda.

        Args:
            domains (list): Lista de criterios de filtro.

        Returns:
            int: Número de registros que coinciden con el filtro.
        """
        return self.api_client.client_execute_kw(self._model_account_line, 'search_count', domains, action_data)

    def read_account_line(self, domains, action_data={}):
        """
        Obtiene los datos de líneas de órdenes de facturación específicas por ID.

        Args:
            domains (list): Lista de IDs de las líneas de órdenes.
            action_data (dict, opcional): Campos específicos para recuperar.

        Returns:
            list: Datos de las líneas de órdenes especificadas.
        """
        return self.api_client.client_execute_kw(self._model_account_line, 'read', domains, action_data)

    def create_account_line(self, domains, action_data):
        """
        Crea una nueva línea de orden de facturación.

        Args:
            domains (list): No se utiliza en este método, pero se mantiene por consistencia.
            action_data (dict): Datos para inicializar la línea de la orden.

        Returns:
            int: ID de la línea de la orden creada.
        """
        return self.api_client.client_execute_kw(self._model_account_line, 'create', domains, action_data)

    def write_account_line(self, domains, action_data):
        """
        Actualiza una o más líneas de órdenes de facturación.

        Args:
            domains (list): IDs de las líneas de órdenes a actualizar.
            action_data (dict): Campos y valores a actualizar.

        Returns:
            bool: Verdadero si la operación fue exitosa.
        """
        return self.api_client.client_execute_kw(self._model_account_line, 'write', domains, action_data)

    def unlink_account_line(self, domains, action_data={}):
        """
        Elimina líneas de órdenes de facturación.

        Args:
            domains (list): IDs de las líneas de órdenes a eliminar.

        Returns:
            bool: Verdadero si la operación fue exitosa.
        """
        return self.api_client.client_execute_kw(self._model_account_line, 'unlink', domains, action_data)

    # sección de métodos personalizado de la clase
    def get_account(self, account_id, action_data_account={}, action_data_account_line={}):
        """
        Obtiene una factura completa incluyendo detalles, información del cliente, de la empresa y pagos asociados.

        Args:
            account_id (int): ID de la factura a obtener.
            action_data_account (dict, opcional): Datos adicionales para la acción en la factura.
            action_data_account_line (dict, opcional): Datos adicionales para la acción en las líneas de la factura.

        Returns:
            dict: Detalles completos de la factura.

        Raises:
            OdooApiException: Si no se encuentra información asociada a la ID proporcionada.
        """
        account = self.read_account([account_id], action_data_account)
        if not account:
            raise OdooApiException(f'No se encontró información asociada a la ID -> {account_id}')
        account = account[0]

        # Obtener el detalle del documento
        domains_account_line = [['account_id', '=', account['id']]]
        account['lines'] = self.search_read_account_line(domains_account_line, action_data_account_line)

        # Agregar información del cliente
        if 'partner_id' in account and account['partner_id']:
            partner_info = self.partner.search_read([['id', '=', account['partner_id'][0]]], {})[0]
            if len(partner_info) != 0:
                account['partner'] = partner_info[0]
                if 'parent_id' in partner_info and partner_info['parent_id']:
                    parent_info = self.partner.search_read([['id', '=', partner_info['parent_id'][0]]], {})[0]
                    account['partner']['parent'] = parent_info

        # Agregar información de la empresa proveedora
        if 'company_id' in account and account['company_id']:
            company_info = self.company.search_read([['id', '=', account['company_id'][0]]], {})
            if len(company_info) != 0:
                account['company'] = company_info[0]

        # Agregar información del pago
        if 'payment_id' in account and account['payment_id']:
            payment_info = self.payment.search_read([['id', '=', account['payment_id'][0]]], {})
            if len(payment_info) != 0:
                account['payment'] = payment_info[0]

        return account
