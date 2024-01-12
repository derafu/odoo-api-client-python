#
# Odoo: Cliente de API en Python.
# Copyright (C) Dinn Odoo <https://www.dinnodoo.com>
#

from ... import ApiBase

class IrAttachment(ApiBase):
    """
    Clase para interactuar con los adjuntos (IrAttachment) en Odoo a través de la API.

    Esta clase extiende `ApiBase`, proporcionando funcionalidades específicas para operar con el modelo `ir.attachment` en Odoo.
    Se utiliza para gestionar archivos adjuntos, que pueden incluir documentos, imágenes y otros archivos asociados con registros en Odoo.

    :param str api_host: Host de la API. Se obtiene de la clase base.
    :param str api_database: Base de datos de la API. Se obtiene de la clase base.
    :param str api_user: Usuario de la API. Se obtiene de la clase base.
    :param str api_password: Contraseña de la API. Se obtiene de la clase base.
    """

    model = 'ir.attachment'
