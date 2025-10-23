#
# Odoo: Cliente de API en Python.
# Copyright (C) Dinn Odoo <https://www.dinnodoo.com>
#

"""Módulo para gestión de pagos en Odoo."""

from ... import ApiBase


class AccountPayment(ApiBase):

    """
    Clase para interactuar con pagos en Odoo.

    Esta clase extiende `ApiBase`, proporcionando funcionalidades
    específicas para operar con el modelo `account.payment` en Odoo.
    Se utiliza para gestionar los pagos, que incluyen transacciones
    como recibos y pagos en el sistema de contabilidad de Odoo.

    :param str api_host: Host de la API. Se obtiene de la clase
        base.
    :param str api_database: Base de datos de la API. Se obtiene de
        la clase base.
    :param str api_user: Usuario de la API. Se obtiene de la clase
        base.
    :param str api_password: Contraseña de la API. Se obtiene de la
        clase base.
    """

    model = 'account.payment'
