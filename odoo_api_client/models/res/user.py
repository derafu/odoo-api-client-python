#
# Odoo: Cliente de API en Python.
# Copyright (C) Dinn Odoo <https://www.dinnodoo.com>
#

from ... import ApiBase

class ResUser(ApiBase):
    """
    Clase para interactuar con los usuarios en Odoo a través de la API.

    Extiende `ApiBase`, proporcionando funcionalidades para trabajar con el modelo `res.users`.
    Se utiliza para gestionar información de los usuarios del sistema, incluyendo credenciales, roles, y configuraciones personales.

    :param str api_host: Host de la API.
    :param str api_database: Base de datos de la API.
    :param str api_user: Usuario de la API.
    :param str api_password: Contraseña de la API.
    """

    model = 'res.users'
