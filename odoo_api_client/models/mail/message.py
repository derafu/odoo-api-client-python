#
# Odoo: Cliente de API en Python.
# Copyright (C) Dinn Odoo <https://www.dinnodoo.com>
#

from ... import ApiBase

class MailMessage(ApiBase):
    """
    Clase para interactuar con los mensajes de correo en Odoo a través de la API.

    Extiende `ApiBase`, proporcionando funcionalidades para trabajar con el modelo `mail.message`.
    Se utiliza para gestionar mensajes de correo electrónico, incluyendo correos enviados y recibidos en Odoo.

    :param str api_host: Host de la API.
    :param str api_database: Base de datos de la API.
    :param str api_user: Usuario de la API.
    :param str api_password: Contraseña de la API.
    """

    model = 'mail.message'
