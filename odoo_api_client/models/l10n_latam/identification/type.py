#
# Odoo: Cliente de API en Python.
# Copyright (C) Dinn Odoo <https://www.dinnodoo.com>
#

"""Módulo para tipos de identificación en localización LATAM."""

from .... import ApiBase


class L10nLatamIdentificationType(ApiBase):

    """
    Clase para interactuar con tipos de identificación LATAM.

    Esta clase extiende `ApiBase`, proporcionando funcionalidades
    específicas para operar con el modelo
    `l10n_latam.identification.type` en Odoo. Se utiliza para
    gestionar los tipos de identificación personal o empresarial
    usados en los países de América Latina.

    :param str api_host: Host de la API.
    :param str api_database: Base de datos de la API.
    :param str api_user: Usuario de la API.
    :param str api_password: Contraseña de la API.
    """

    model = 'l10n_latam.identification.type'
