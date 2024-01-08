#!/usr/bin/python3
# -*- coding: utf-8 -*-

from ...base import OdooApiBase


class ResUser(OdooApiBase):
    """
    Clase para manejar operaciones con usuarios (users) en la API de Odoo.

    Esta clase se especializa en la gestión del modelo 'res.user', permitiendo realizar operaciones
    como crear, leer, actualizar y eliminar registros de usuarios en Odoo. Hereda de `OdooApiBase`,
    lo cual le permite utilizar todos los métodos CRUD definidos en la clase base.

    Atributos heredados:
        api_client (ApiClientOdoo): Cliente de la API de Odoo.
        _model (str): Modelo de Odoo sobre el cual opera la instancia (`res.user` en este caso).

    Métodos heredados:
        search, search_read, search_count, read, create, write, unlink
    """

    def __init__(self, api_host: str, api_database: str, api_user: str, api_password: str):
        """
        Inicializa la clase `User`, estableciendo la conexión con la API de Odoo y definiendo
        el modelo específico 'res.user' con el que trabajará.

        Args:
            api_host (str): Host de la API de Odoo.
            api_database (str): Nombre de la base de datos de Odoo.
            api_user (str): Usuario de la API de Odoo.
            api_password (str): Contraseña del usuario de la API.
        """
        super().__init__(api_host, api_database, api_user, api_password)
        self._model = 'res.user'
