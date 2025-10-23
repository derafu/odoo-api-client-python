#
# Odoo: Cliente de API en Python.
# Copyright (C) Dinn Odoo <https://www.dinnodoo.com>
#

"""Módulo para gestión de plantillas de productos en Odoo."""

from ... import ApiBase


class ProductTemplate(ApiBase):

    """
    Clase para interactuar con plantillas de productos en Odoo.

    Esta clase extiende `ApiBase`, proporcionando funcionalidades
    específicas para operar con el modelo `product.template` en Odoo.
    Se utiliza para gestionar las plantillas de productos, que son
    los registros maestros para la creación de variantes de productos
    en Odoo. Las plantillas de productos contienen información como
    nombre del producto, descripción, precios, y otras
    configuraciones relevantes.

    :param str api_host: Host de la API. Se obtiene de la clase
        base.
    :param str api_database: Base de datos de la API. Se obtiene de
        la clase base.
    :param str api_user: Usuario de la API. Se obtiene de la clase
        base.
    :param str api_password: Contraseña de la API. Se obtiene de la
        clase base.
    """

    model = 'product.template'
