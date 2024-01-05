#!/usr/bin/python3
# -*- coding: utf-8 -*-

from ...base import OdooApiBase

from .order_line import SaleOrderLine
from ..res.partner import ResPartner
from ..res.company import ResCompany
from ..product.template import ProductTemplate

from ...exceptions import OdooApiException


class SaleOrder(OdooApiBase):
    """
    Clase para gestionar las operaciones de ventas en la API de Odoo.
    Permite manejar órdenes de venta y líneas de órdenes, así como interactuar con modelos relacionados.

    Atributos:
        partner (ResPartner): Instancia de ResPartner para interactuar con el modelo de socios.
        company (ResCompany): Instancia de ResCompany para interactuar con el modelo de compañías.
    """

    _model = 'sale.order'

    def __init__(self, api_host: str, api_database: str, api_user: str, api_password: str):
        """
        Inicializa la clase SaleOrder, creando instancias de ResPartner y ResCompany.
        """
        super().__init__(api_host, api_database, api_user, api_password)
        self.res_partner = ResPartner(self.api_host, self.api_database, self.api_user, self.api_password)
        self.res_company = ResCompany(self.api_host, self.api_database, self.api_user, self.api_password)
        self.sale_order_line = SaleOrderLine(self.api_host, self.api_database, self.api_user, self.api_password)
        self.product_template = ProductTemplate(self.api_host, self.api_database, self.api_user, self.api_password)

    # sección de métodos personalizado de la clase
    def get_sale_order(self, sale_id, action_data_sale = {}, action_data_sale_line = {}, action_data_product = {}, action_data_company = {}):
        """
        Obtiene una orden completa incluyendo detalles, información del cliente y de la empresa.

        Args:
            sale_id (int): ID de la orden a obtener.
            action_data_sale (dict, opcional): Datos adicionales para la acción en la orden.
            action_data_sale_line (dict, opcional): Datos adicionales para la acción en las líneas de la orden.

        Returns:
            dict: Detalles completos de la orden.
        """
        sale = self.read([int(sale_id)], action_data_sale)
        if not sale:
            raise OdooApiException('No se encontro información asocidada a la ID -> %(sale_id)s' % {'sale_id': sale_id})
        sale = sale[0]

        # obtener el detalle del documento
        domains_sale_line = [['order_id', '=', sale['id']]]
        sale['lines'] = self.sale_order_line.search_read(domains_sale_line, action_data_sale_line)

        # obtener información del producto
        for line in sale['lines']:
            if line['product_id'] != False:
                domains_product = [['id', '=', line['product_id'][0]]]
                product = self.product_template.search_read(domains_product, action_data_product)
                line['product'] = {}
                if product:
                    line['product'] = product[0]

        # Agrega información del cliente
        if 'partner_id' in sale and sale['partner_id']:
            domains_partner = [['id', '=', sale['partner_id'][0]]]
            partner = self.res_partner.search_read(domains_partner)
            if partner:
                sale['partner'] = partner[0]
                if 'parent_id' in sale['partner'] and sale['partner']['parent_id'] != False and sale['partner']['parent_id'] != None:
                    domains_parent = [['id', '=', sale['partner']['parent_id'][0]]]
                    sale['partner'] = self.res_partner.search_read(domains_parent)[0]

        # obtener información de la empresa proveedora
        if 'company_id' in sale and sale['company_id']:
            domains_company_provider = [['id', '=', sale['company_id'][0]]]
            company = self.res_company.search_read(domains_company_provider, action_data_company)
            if company:
                sale['company'] = company[0]
        return sale
