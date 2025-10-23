#
# Odoo: Cliente de API en Python.
# Copyright (C) Dinn Odoo <https://www.dinnodoo.com>
#

"""Módulo para gestión de compañías en Odoo."""

from ... import ApiBase


class ResCompany(ApiBase):

    """
    Clase para interactuar con compañías en Odoo.

    Esta clase extiende `ApiBase`, proporcionando funcionalidades
    específicas para operar con el modelo `res.company` en Odoo. Se
    utiliza para gestionar información de las compañías, incluyendo
    datos como nombre de la compañía, dirección, configuración
    fiscal, etc.

    :param str api_host: Host de la API.
    :param str api_database: Base de datos de la API.
    :param str api_user: Usuario de la API.
    :param str api_password: Contraseña de la API.
    """

    model = 'res.company'
