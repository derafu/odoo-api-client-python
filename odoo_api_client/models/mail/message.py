#
# Odoo: Cliente de API en Python.
# Copyright (C) Dinn Odoo <https://www.dinnodoo.com>
#

"""Módulo para gestión de mensajes en Odoo."""

from ... import ApiBase


class MailMessage(ApiBase):

    """
    Clase para interactuar con mensajes de correo en Odoo.

    Extiende `ApiBase`, proporcionando funcionalidades para trabajar
    con el modelo `mail.message`. Se utiliza para gestionar mensajes
    de correo electrónico, incluyendo correos enviados y recibidos en
    Odoo.

    :param str api_host: Host de la API.
    :param str api_database: Base de datos de la API.
    :param str api_user: Usuario de la API.
    :param str api_password: Contraseña de la API.
    """

    model = 'mail.message'
