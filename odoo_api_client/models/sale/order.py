#!/usr/bin/python3
# -*- coding: utf-8 -*-

from ...base import OdooApiBase
from ..res.partner import Partner
from ..res.company import Company

from ...exceptions import OdooApiException

class SaleOrder(OdooApiBase):
    """
    Clase para gestionar las operaciones de ventas en la API de Odoo.
    Permite manejar órdenes de venta y líneas de órdenes, así como interactuar con modelos relacionados.

    Atributos:
        partner (Partner): Instancia de Partner para interactuar con el modelo de socios.
        company (Company): Instancia de Company para interactuar con el modelo de compañías.
    """

    _model_sale = 'sale.order'
    _model_sale_line = 'sale.order.line'

    def __init__(self, api_host: str, api_database: str, api_user: str, api_password: str):
        """
        Inicializa la clase SaleOrder, creando instancias de Partner y Company.
        """
        super().__init__(api_host, api_database, api_user, api_password)
        self.partner = Partner(self.api_host, self.api_database, self.api_user, self.api_password)
        self.company = Company(self.api_host, self.api_database, self.api_user, self.api_password)

    # Métodos para el manejo del encabezado de la orden
    def search_sale(self, domains, action_data={}):
        """
        Busca órdenes de venta basado en un filtro de dominio.

        Args:
            domains (list): Lista de criterios de filtro.
            action_data (dict, opcional): Datos adicionales para la acción.

        Returns:
            list: Identificadores de órdenes que coinciden con el filtro.
        """
        return self.api_client.client_execute_kw(self._model_sale, 'search', domains, action_data)

    def search_read_sale(self, domains, action_data={}):
        """
        Realiza una búsqueda y lectura de órdenes de venta.

        Args:
            domains (list): Lista de criterios de filtro.
            action_data (dict, opcional): Datos adicionales para la acción, como campos específicos para recuperar.

        Returns:
            list: Datos de los registros que coinciden con el filtro.
        """
        return self.api_client.client_execute_kw(self._model_sale, 'search_read', domains, action_data)

    def search_count_sale(self, domains, action_data={}):
        """
        Cuenta el número de órdenes de venta que coinciden con un filtro de búsqueda.

        Args:
            domains (list): Lista de criterios de filtro.

        Returns:
            int: Número de registros que coinciden con el filtro.
        """
        return self.api_client.client_execute_kw(self._model_sale, 'search_count', domains, action_data)

    def read_sale(self, domains, action_data={}):
        """
        Obtiene los datos de órdenes de venta específicas por ID.

        Args:
            domains (list): Lista de IDs de las órdenes.
            action_data (dict, opcional): Campos específicos para recuperar.

        Returns:
            list: Datos de las órdenes especificadas.
        """
        return self.api_client.client_execute_kw(self._model_sale, 'read', domains, action_data)

    def create_sale(self, domains, action_data):
        """
        Crea una nueva orden de venta.

        Args:
            domains (list): No se utiliza en este método, pero se mantiene por consistencia.
            action_data (dict): Datos para inicializar la orden.

        Returns:
            int: ID de la orden creada.
        """
        return self.api_client.client_execute_kw(self._model_sale, 'create', domains, action_data)

    def write_sale(self, domains, action_data):
        """
        Actualiza una o más órdenes de venta.

        Args:
            domains (list): IDs de las órdenes a actualizar.
            action_data (dict): Campos y valores a actualizar.

        Returns:
            bool: Verdadero si la operación fue exitosa.
        """
        return self.api_client.client_execute_kw(self._model_sale, 'write', domains, action_data)

    def unlink_sale(self, domains, action_data={}):
        """
        Elimina órdenes de venta.

        Args:
            domains (list): IDs de las órdenes a eliminar.

        Returns:
            bool: Verdadero si la operación fue exitosa.
        """
        return self.api_client.client_execute_kw(self._model_sale, 'unlink', domains, action_data)

    # Métodos para el manejo de detalles de la orden
    def search_sale_line(self, domains, action_data={}):
        """
        Busca líneas de órdenes de venta basado en un filtro de dominio.

        Args:
            domains (list): Lista de criterios de filtro.

        Returns:
            list: Identificadores de líneas de órdenes que coinciden con el filtro.
        """
        return self.api_client.client_execute_kw(self._model_sale_line, 'search', domains, action_data)

    def search_read_sale_line(self, domains, action_data={}):
        """
        Realiza una búsqueda y lectura de líneas de órdenes de venta.

        Args:
            domains (list): Lista de criterios de filtro.
            action_data (dict, opcional): Datos adicionales para la acción, como campos específicos para recuperar.

        Returns:
            list: Datos de los registros que coinciden con el filtro.
        """
        return self.api_client.client_execute_kw(self._model_sale_line, 'search_read', domains, action_data)

    def search_count_sale_line(self, domains, action_data={}):
        """
        Cuenta el número de líneas de órdenes de venta que coinciden con un filtro de búsqueda.

        Args:
            domains (list): Lista de criterios de filtro.

        Returns:
            int: Número de registros que coinciden con el filtro.
        """
        return self.api_client.client_execute_kw(self._model_sale_line, 'search_count', domains, action_data)

    def read_sale_line(self, domains, action_data={}):
        """
        Obtiene los datos de líneas de órdenes de venta específicas por ID.

        Args:
            domains (list): Lista de IDs de las líneas de órdenes.
            action_data (dict, opcional): Campos específicos para recuperar.

        Returns:
            list: Datos de las líneas de órdenes especificadas.
        """
        return self.api_client.client_execute_kw(self._model_sale_line, 'read', domains, action_data)

    def create_sale_line(self, domains, action_data):
        """
        Crea una nueva línea de orden de venta.

        Args:
            domains (list): No se utiliza en este método, pero se mantiene por consistencia.
            action_data (dict): Datos para inicializar la línea de la orden.

        Returns:
            int: ID de la línea de la orden creada.
        """
        return self.api_client.client_execute_kw(self._model_sale_line, 'create', domains, action_data)

    def write_sale_line(self, domains, action_data):
        """
        Actualiza una o más líneas de órdenes de venta.

        Args:
            domains (list): IDs de las líneas de órdenes a actualizar.
            action_data (dict): Campos y valores a actualizar.

        Returns:
            bool: Verdadero si la operación fue exitosa.
        """
        return self.api_client.client_execute_kw(self._model_sale_line, 'write', domains, action_data)

    def unlink_sale_line(self, domains, action_data={}):
        """
        Elimina líneas de órdenes de venta.

        Args:
            domains (list): IDs de las líneas de órdenes a eliminar.

        Returns:
            bool: Verdadero si la operación fue exitosa.
        """
        return self.api_client.client_execute_kw(self._model_sale_line, 'unlink', domains, action_data)

    # sección de métodos personalizado de la clase
    def get_sale(self, sale_id, action_data_sale = {}, action_data_sale_line = {}):
        """
        Obtiene una orden completa incluyendo detalles, información del cliente y de la empresa.

        Args:
            sale_id (int): ID de la orden a obtener.
            action_data_sale (dict, opcional): Datos adicionales para la acción en la orden.
            action_data_sale_line (dict, opcional): Datos adicionales para la acción en las líneas de la orden.

        Returns:
            dict: Detalles completos de la orden.
        """
        # si no es un diccionario significa que se esta pasando la ID y se debe buscar la orden
        sale = self.read_sale([sale_id], action_data_sale)
        if sale is None or len(sale) == 0:
            raise OdooApiException('No se encontro información asocidada a la ID -> %(sale_id)s' % {'sale_id': sale_id})
        sale = sale[0]

        # obtener el detalle del documento
        domains_sale_line = [['order_id', '=', sale['id']]]
        sale['lines'] = self.search_read_sale_line(domains_sale_line, action_data_sale_line)

        # Agrega información del cliente
        if 'partner_id' in sale and sale['partner_id']:
            domains_sale_partner = [['id', '=', sale['partner_id'][0]]]
            partner = self.partner.search_read(domains_sale_partner)
            if len(partner) != 0:
                sale['partner'] = partner[0]
                if 'parent_id' in sale['partner'] and sale['partner']['parent_id'] != False and sale['partner']['parent_id'] != None:
                    domains_sale_partner = [['id', '=', sale['partner']['parent_id'][0]]]
                    sale['partner'] = self.partner.search_read(domains_sale_partner)[0]

        # obtener información de la empresa proveedora
        if 'company_id' in sale and sale['company_id']:
            domains_sale_company_provider = [['id', '=', sale['company_id'][0]]]
            company = self.company.search_read(domains_sale_company_provider)
            if len(company) != 0:
                sale['company'] = company[0]
        return sale
