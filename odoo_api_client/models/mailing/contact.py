#
# Odoo: Cliente de API en Python.
# Copyright (C) Dinn Odoo <https://www.dinnodoo.com>
#

"""Módulo para gestionar contactos de mailing en Odoo."""

from ... import ApiBase


class MailingContact(ApiBase):

    """
    Clase para gestionar contactos de mailing.

    Esta clase extiende `ApiBase`, proporcionando funcionalidades
    específicas para interactuar con el modelo `mailing.contact` en
    Odoo. Permite crear, leer, actualizar y eliminar contactos de
    mailing, así como asociarlos con listas de correo y gestionar su
    estado de suscripción.

    La clase facilita la administración de contactos de mailing en
    campañas de marketing por correo, permitiendo que estos contactos
    se incluyan en listas específicas y se gestionen de manera
    centralizada a través de la API.

    :param str api_host: Host de la API. Se obtiene de la clase
        base.
    :param str api_database: Base de datos de la API. Se obtiene de
        la clase base.
    :param str api_user: Usuario de la API. Se obtiene de la clase
        base.
    :param str api_password: Contraseña de la API. Se obtiene de la
        clase base.
    """

    model = 'mailing.contact'
