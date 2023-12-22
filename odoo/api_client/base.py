#!/usr/bin/python3
# -*- coding: utf-8 -*-

from .client import ApiClientOdoo
from .exceptions import OdooApiException


class OdooApiBase:
    """
    Gestor de servicios para la API de Odoo.
    Esta clase utiliza ApiClientOdoo para interactuar con la API de Odoo.

    Atributos:
        api_client (ApiClientOdoo): Cliente de la API de Odoo.
    """

    def __init__(self, api_host: str, api_database: str, api_user: str, api_password: str):
        """
        Inicializa el gestor de servicios de Odoo creando una instancia de ApiClientOdoo.

        Args:
            api_host (str): Host de la API de Odoo.
            api_database (str): Nombre de la base de datos de Odoo.
            api_user (str): Usuario de la API de Odoo.
            api_password (str): Contraseña del usuario de la API.
        """
        self.api_host =  api_host
        self.api_database =  api_database
        self.api_user =  api_user
        self.api_password =  api_password
        self.api_client = ApiClientOdoo(self.api_host, self.api_database, self.api_user, self.api_password)
