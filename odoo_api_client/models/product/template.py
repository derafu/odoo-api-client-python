#!/usr/bin/python3
# -*- coding: utf-8 -*-

from ...base import OdooApiBase


class ProductTemplate(OdooApiBase):
    """
    Clase para gestionar operaciones con plantillas de productos en la API de Odoo.

    Esta clase especializa la gestión del modelo 'product.template', permitiendo realizar operaciones
    como crear, leer, actualizar y eliminar plantillas de productos. Hereda de `OdooApiBase`, lo cual
    le permite usar todos los métodos CRUD definidos en la clase base.

    Atributos heredados:
        api_client (ApiClientOdoo): Cliente de la API de Odoo.
        _model (str): Modelo de Odoo sobre el cual opera la instancia (`product.template` en este caso).

    Métodos heredados:
        search, search_read, search_count, read, create, write, unlink
    """

    def __init__(self, api_host: str, api_database: str, api_user: str, api_password: str):
        """
        Inicializa la clase `ProductTemplate`, estableciendo la conexión con la API de Odoo y definiendo
        el modelo específico 'product.template' con el que trabajará.

        Args:
            api_host (str): Host de la API de Odoo.
            api_database (str): Nombre de la base de datos de Odoo.
            api_user (str): Usuario de la API de Odoo.
            api_password (str): Contraseña del usuario de la API.
        """
        super().__init__(api_host, api_database, api_user, api_password)
        self._model = 'product.template'
