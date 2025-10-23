#
# Odoo: Cliente de API en Python.
# Copyright (C) Dinn Odoo <https://www.dinnodoo.com>
#

"""Módulo para envío de movimientos contables en Odoo."""

from ... import ApiBase


class AccountMoveSend(ApiBase):

    """
    Clase para interactuar con envío de movimientos contables.

    Esta clase hereda de `ApiBase`, utilizando su funcionalidad para
    conectar y operar con la API de Odoo. Está específicamente
    enfocada en el modelo `account.move.send`, que se utiliza para
    gestionar el envío de facturas o movimientos contables en Odoo,
    permitiendo acciones como la preparación y envío por correo
    electrónico de estos documentos.

    A través de esta clase, se pueden automatizar tareas como el
    envío de facturas a clientes, integrando la funcionalidad de Odoo
    en aplicaciones externas o procesos automatizados.

    :param str api_host: Host de la API. Se obtiene de la clase
        base.
    :param str api_database: Base de datos de la API. Se obtiene de
        la clase base.
    :param str api_user: Usuario de la API. Se obtiene de la clase
        base.
    :param str api_password: Contraseña de la API. Se obtiene de la
        clase base.
    """

    model = 'account.move.send'
