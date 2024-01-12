#
# Odoo: Cliente de API en Python.
# Copyright (C) Dinn Odoo <https://www.dinnodoo.com>
#

from ... import ApiBase

class ResCountry(ApiBase):
    """
    Clase para interactuar con los países en Odoo a través de la API.

    Extiende `ApiBase`, proporcionando funcionalidades para trabajar con el modelo `res.country`.
    Se utiliza para gestionar información relacionada con los países, incluyendo nombres, códigos y configuraciones regionales.

    :param str api_host: Host de la API.
    :param str api_database: Base de datos de la API.
    :param str api_user: Usuario de la API.
    :param str api_password: Contraseña de la API.
    """

    model = 'res.country'
