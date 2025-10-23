#
# Odoo: Cliente de API en Python.
# Copyright (C) Dinn Odoo <https://www.dinnodoo.com>
#

"""Módulo para gestión de países en Odoo."""

from ... import ApiBase


class ResCountry(ApiBase):

    """
    Clase para interactuar con países en Odoo.

    Extiende `ApiBase`, proporcionando funcionalidades para trabajar
    con el modelo `res.country`. Se utiliza para gestionar
    información relacionada con los países, incluyendo nombres,
    códigos y configuraciones regionales.

    :param str api_host: Host de la API.
    :param str api_database: Base de datos de la API.
    :param str api_user: Usuario de la API.
    :param str api_password: Contraseña de la API.
    """

    model = 'res.country'
