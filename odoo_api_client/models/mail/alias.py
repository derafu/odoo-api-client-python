#
# Odoo: Cliente de API en Python.
# Copyright (C) Dinn Odoo <https://www.dinnodoo.com>
#

"""Módulo para gestión de alias de correo en Odoo."""

from ... import ApiBase


class MailAlias(ApiBase):

    """
    Clase para interactuar con alias de correo en Odoo.

    Extiende `ApiBase`, proporcionando funcionalidades para trabajar
    con el modelo `mail.alias`. Se utiliza para gestionar los alias
    de correo electrónico, que son direcciones de email asociadas a
    modelos específicos en Odoo.

    :param str api_host: Host de la API.
    :param str api_database: Base de datos de la API.
    :param str api_user: Usuario de la API.
    :param str api_password: Contraseña de la API.
    """

    model = 'mail.alias'
