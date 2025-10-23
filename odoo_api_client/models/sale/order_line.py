#
# Odoo: Cliente de API en Python.
# Copyright (C) Dinn Odoo <https://www.dinnodoo.com>
#

"""Módulo para gestión de líneas de pedidos de venta en Odoo."""

from ... import ApiBase


class SaleOrderLine(ApiBase):

    """
    Clase para interactuar con líneas de pedido de venta en Odoo.

    Esta clase extiende `ApiBase`, proporcionando funcionalidades
    específicas para operar con el modelo `sale.order.line` en Odoo.
    Se utiliza para gestionar las líneas de detalle de los pedidos de
    venta, incluyendo productos, cantidades, precios y otros datos
    relacionados con los artículos específicos dentro de un pedido de
    venta.

    :param str api_host: Host de la API. Se obtiene de la clase
        base.
    :param str api_database: Base de datos de la API. Se obtiene de
        la clase base.
    :param str api_user: Usuario de la API. Se obtiene de la clase
        base.
    :param str api_password: Contraseña de la API. Se obtiene de la
        clase base.
    """

    model = 'sale.order.line'
