#
# Odoo: Cliente de API en Python.
# Copyright (C) Dinn Odoo <https://www.dinnodoo.com>
#

"""Módulo para tipos de documentos en localización LATAM."""

from .... import ApiBase


class L10nLatamDocumentType(ApiBase):

    """
    Clase para interactuar con tipos de documentos LATAM en Odoo.

    Esta clase extiende `ApiBase`, proporcionando funcionalidades
    específicas para operar con el modelo `l10n_latam.document.type`
    en Odoo. Se utiliza para gestionar tipos de documentos
    relacionados con las localizaciones contables de países de
    América Latina, tales como tipos de facturas, notas de crédito,
    y otros documentos contables relevantes para la región.

    :param str api_host: Host de la API. Se obtiene de la clase
        base.
    :param str api_database: Base de datos de la API. Se obtiene de
        la clase base.
    :param str api_user: Usuario de la API. Se obtiene de la clase
        base.
    :param str api_password: Contraseña de la API. Se obtiene de la
        clase base.
    """

    model = 'l10n_latam.document.type'
