#
# Odoo: Cliente de API en Python.
# Copyright (C) Dinn Odoo <https://www.dinnodoo.com>
#

from ... import ApiBase

class MailAlias(ApiBase):
    """
    Clase para interactuar con los alias de correo en Odoo a través de la API.

    Extiende `ApiBase`, proporcionando funcionalidades para trabajar con el modelo `mail.alias`.
    Se utiliza para gestionar los alias de correo electrónico, que son direcciones de email asociadas a modelos específicos en Odoo.

    :param str api_host: Host de la API.
    :param str api_database: Base de datos de la API.
    :param str api_user: Usuario de la API.
    :param str api_password: Contraseña de la API.
    """

    model = 'mail.alias'
