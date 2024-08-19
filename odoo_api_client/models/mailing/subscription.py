#
# Odoo: Cliente de API en Python.
# Copyright (C) Dinn Odoo <https://www.dinnodoo.com>
#

from ... import ApiBase

class MailingSubscription(ApiBase):
    """
    Clase para gestionar las suscripciones de contactos a listas de correo en Odoo a través de la API.

    Esta clase extiende `ApiBase`, proporcionando funcionalidades específicas para interactuar con el modelo `mailing.subscription` en Odoo.
    Permite crear, leer, actualizar y eliminar suscripciones, así como gestionar el estado de los contactos en listas de correo.

    La clase facilita la administración de suscripciones de contactos a listas de mailing, permitiendo agregar o remover contactos a campañas de marketing específicas,
    y gestionar el estado de su suscripción (activo, inactivo, cancelado, etc.).

    :param str api_host: Host de la API. Se obtiene de la clase base.
    :param str api_database: Base de datos de la API. Se obtiene de la clase base.
    :param str api_user: Usuario de la API. Se obtiene de la clase base.
    :param str api_password: Contraseña de la API. Se obtiene de la clase base.
    """

    model = 'mailing.subscription'
