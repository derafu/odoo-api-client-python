#
# Odoo: Cliente de API en Python.
# Copyright (C) Dinn Odoo <https://www.dinnodoo.com>
#

"""Módulo para gestión de equipos de soporte en Odoo."""

from ... import ApiBase


class HelpdeskTeam(ApiBase):

    """
    Clase para interactuar con equipos de soporte en Odoo.

    Esta clase extiende `ApiBase`, proporcionando funcionalidades
    específicas para operar con el modelo `helpdesk.team` en Odoo. Se
    utiliza para gestionar equipos de soporte técnico, incluyendo la
    configuración de sus propiedades y el manejo de sus operaciones.

    :param str api_host: Host de la API. Se obtiene de la clase
        base.
    :param str api_database: Base de datos de la API. Se obtiene de
        la clase base.
    :param str api_user: Usuario de la API. Se obtiene de la clase
        base.
    :param str api_password: Contraseña de la API. Se obtiene de la
        clase base.
    """

    model = 'helpdesk.team'
