#!/usr/bin/python3
# -*- coding: utf-8 -*-

from ...base import OdooApiBase

from .order_line import SaleOrderLine
from ..res.partner import ResPartner
from ..res.company import ResCompany
from ..product.template import ProductTemplate
from ..mail.message import MailMessage

from ...exceptions import OdooApiException


class SaleOrder(OdooApiBase):
    """
    Clase para gestionar operaciones con órdenes de venta (Sale Order) en la API de Odoo.

    Permite manejar órdenes de venta y sus líneas asociadas, así como interactuar con modelos relacionados
    como socios (partners), compañías (companies) y plantillas de productos (product templates). Hereda de
    `OdooApiBase`, lo cual le permite utilizar todos los métodos CRUD definidos en la clase base.

    Atributos:
        res_partner (ResPartner): Instancia de ResPartner para interactuar con el modelo de socios.
        res_company (ResCompany): Instancia de ResCompany para interactuar con el modelo de compañías.
        sale_order_line (SaleOrderLine): Instancia de SaleOrderLine para interactuar con las líneas de órdenes de venta.
        product_template (ProductTemplate): Instancia de ProductTemplate para interactuar con plantillas de productos.

    Atributos heredados:
        api_client (ApiClientOdoo): Cliente de la API de Odoo.
        model (str): Modelo de Odoo sobre el cual opera la instancia (`sale.order` en este caso).

    Métodos heredados:
        search, search_read, search_count, read, create, write, unlink
    """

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
    def product_template(self):
        if not hasattr(self, '_product_template'):
            self._product_template = ProductTemplate(self.api_host, self.api_database, self.api_user, self.api_password)
        return self._product_template

    @property
    def sale_order_line(self):
        if not hasattr(self, '_sale_order_line'):
            self._sale_order_line = SaleOrderLine(self.api_host, self.api_database, self.api_user, self.api_password)
        return self._sale_order_line

    @property
    def mail_message(self):
        if not hasattr(self, '_mail_message'):
            self._mail_message = MailMessage(self.api_host, self.api_database, self.api_user, self.api_password)
        return self._mail_message


    def __init__(self, api_host: str, api_database: str, api_user: str, api_password: str):
        """
        Inicializa la clase `SaleOrder`, creando instancias de ResPartner, ResCompany, SaleOrderLine y ProductTemplate.

        Args:
            api_host (str): Host de la API de Odoo.
            api_database (str): Nombre de la base de datos de Odoo.
            api_user (str): Usuario de la API de Odoo.
            api_password (str): Contraseña del usuario de la API.
        """
        super().__init__(api_host, api_database, api_user, api_password)
        self.model = 'sale.order'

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
        sale = self.read([int(sale_id)], action_data = action_data_sale)
        if not sale:
            raise OdooApiException('No se encontro información asocidada a la ID -> %(sale_id)s' % {'sale_id': sale_id})
        sale = sale[0]

        # obtener el detalle del documento
        domains_sale_line = [['order_id', '=', sale['id']]]
        sale['lines'] = self.sale_order_line.search_read(domains_sale_line, action_data = action_data_sale_line)

        # obtener información del producto
        for line in sale['lines']:
            if line['product_id'] != False:
                product = self.product_template.read([line['product_id'][0]], action_data = action_data_product)
                line['product'] = {}
                if product:
                    line['product'] = product[0]

        # Agrega información del cliente
        if 'partner_id' in sale and sale['partner_id']:
            partner = self.res_partner.read([sale['partner_id'][0]])
            if partner:
                sale['partner'] = partner[0]
                if 'parent_id' in sale['partner'] and sale['partner']['parent_id'] != False and sale['partner']['parent_id'] != None:
                    sale['partner'] = self.res_partner.read([sale['partner']['parent_id'][0]])[0]

        # obtener información de la empresa proveedora
        if 'company_id' in sale and sale['company_id']:
            company = self.res_company.read([sale['company_id'][0]], action_data = action_data_company)
            if company:
                sale['company'] = company[0]
        return sale
