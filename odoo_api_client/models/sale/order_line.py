#!/usr/bin/python3
# -*- coding: utf-8 -*-

from ...base import OdooApiBase


class SaleOrderLine(OdooApiBase):
    """
    Clase para gestionar las operaciones de ventas en la API de Odoo.
    Permite manejar órdenes de venta y líneas de órdenes, así como interactuar con modelos relacionados.

    """

    def __init__(self, api_host: str, api_database: str, api_user: str, api_password: str):
        super().__init__(api_host, api_database, api_user, api_password)
        self._model = 'sale.order.line'
