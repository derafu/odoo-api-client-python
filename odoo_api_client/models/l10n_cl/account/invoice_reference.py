#
# Odoo: Cliente de API en Python.
# Copyright (C) Dinn Odoo <https://www.dinnodoo.com>
#

"""Módulo para referencias de factura en localización chilena."""

from .... import ApiBase


class L10nClAccountInoiceReference(ApiBase):

    """
    Clase para interactuar con referencias de factura de Chile.

    Esta clase extiende `ApiBase`, proporcionando funcionalidades
    específicas para operar con el modelo
    `l10n_cl.account.invoice.reference` en Odoo. Se utiliza para
    gestionar las referencias asociadas a las facturas en el contexto
    de la localización contable de Chile. Esto incluye la
    administración de datos como referencias de documentos, códigos de
    referencia, razones de referencia, entre otros elementos
    relacionados con las facturas en Chile.

    :param str api_host: Host de la API. Se obtiene de la clase
        base.
    :param str api_database: Base de datos de la API. Se obtiene de
        la clase base.
    :param str api_user: Usuario de la API. Se obtiene de la clase
        base.
    :param str api_password: Contraseña de la API. Se obtiene de la
        clase base.
    """

    model = 'l10n_cl.account.invoice.reference'
