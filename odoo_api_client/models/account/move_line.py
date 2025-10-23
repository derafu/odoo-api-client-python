#
# Odoo: Cliente de API en Python.
# Copyright (C) Dinn Odoo <https://www.dinnodoo.com>
#

"""Módulo para gestión de líneas de movimientos contables en Odoo."""

from ... import ApiBase


class AccountMoveLine(ApiBase):

    """
    Clase para interactuar con líneas de movimientos contables.

    Esta clase hereda de `ApiBase`, utilizando su funcionalidad para
    conectar y operar con la API de Odoo. Está específicamente
    enfocada en el modelo `account.move.line`, que representa las
    líneas de los movimientos contables en Odoo.

    :param str api_host: Host de la API. Se obtiene de la clase
        base.
    :param str api_database: Base de datos de la API. Se obtiene de
        la clase base.
    :param str api_user: Usuario de la API. Se obtiene de la clase
        base.
    :param str api_password: Contraseña de la API. Se obtiene de la
        clase base.
    """

    model = 'account.move.line'
