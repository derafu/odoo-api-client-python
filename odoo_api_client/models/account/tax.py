#
# Odoo: Cliente de API en Python.
# Copyright (C) Dinn Odoo <https://www.dinnodoo.com>
#

from ... import ApiBase

class AccountTax(ApiBase):
    """
    Clase para interactuar con los impuestos en Odoo a través de la API.

    Esta clase extiende `ApiBase`, proporcionando funcionalidades específicas para operar con el modelo `account.tax` en Odoo.
    Se utiliza para gestionar los impuestos relacionados con las transacciones financieras en el sistema de contabilidad de Odoo.

    :param str api_host: Host de la API. Se obtiene de la clase base.
    :param str api_database: Base de datos de la API. Se obtiene de la clase base.
    :param str api_user: Usuario de la API. Se obtiene de la clase base.
    :param str api_password: Contraseña de la API. Se obtiene de la clase base.
    """

    model = 'account.tax'
