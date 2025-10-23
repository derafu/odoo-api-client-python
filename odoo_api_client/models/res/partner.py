#
# Odoo: Cliente de API en Python.
# Copyright (C) Dinn Odoo <https://www.dinnodoo.com>
#

"""Módulo para gestión de socios comerciales en Odoo."""

from ... import ApiBase


class ResPartner(ApiBase):

    """
    Clase para interactuar con socios comerciales en Odoo.

    Extiende `ApiBase`, proporcionando funcionalidades para trabajar
    con el modelo `res.partner`. Se utiliza para gestionar
    información de los socios comerciales, incluyendo nombres,
    contactos, direcciones y datos fiscales.

    :param str api_host: Host de la API.
    :param str api_database: Base de datos de la API.
    :param str api_user: Usuario de la API.
    :param str api_password: Contraseña de la API.
    """

    model = 'res.partner'
