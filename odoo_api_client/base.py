#!/usr/bin/python3
# -*- coding: utf-8 -*-

from .client import ApiClientOdoo


class OdooApiBase:
    """
    Gestor de servicios para la API de Odoo.
    Esta clase utiliza ApiClientOdoo para interactuar con la API de Odoo y proporciona métodos
    para realizar operaciones comunes en un modelo específico de Odoo.

    Atributos:
        api_client (ApiClientOdoo): Cliente de la API de Odoo.
    """

    model = None

    def __init__(self, api_host: str, api_database: str, api_user: str, api_password: str):
        """
        Inicializa el gestor de servicios de Odoo para un modelo específico.

        Args:
            api_host (str): Host de la API de Odoo.
            api_database (str): Nombre de la base de datos de Odoo.
            api_user (str): Usuario de la API de Odoo.
            api_password (str): Contraseña del usuario de la API.
            model (str): Modelo de Odoo sobre el cual operar.

        Raises:
            ValueError: Si el modelo no es proporcionado o es inválido.
        """
        self.api_host =  api_host
        self.api_database =  api_database
        self.api_user =  api_user
        self.api_password =  api_password
        self.api_client = ApiClientOdoo(self.api_host, self.api_database, self.api_user, self.api_password)

    def search(self, domains, action_data={}):
        """
        Busca elementos basado en un filtro de dominio.

        Args:
            domains (list): Lista de criterios de filtro.
            action_data (dict, opcional): Datos adicionales para la acción.

        Returns:
            list: Identificadores de órdenes que coinciden con el filtro.
        """
        return self.api_client.client_execute_kw(self.model, 'search', domains = domains, action_data = action_data)

    def search_read(self, domains, action_data={}):
        """
        Realiza una búsqueda y lectura de elementos.

        Args:
            domains (list): Lista de criterios de filtro.
            action_data (dict, opcional): Datos adicionales para la acción, como campos específicos para recuperar.

        Returns:
            list: Datos de los registros que coinciden con el filtro.
        """
        return self.api_client.client_execute_kw(self.model, 'search_read', domains = domains, action_data = action_data)

    def search_count(self, domains, action_data={}):
        """
        Cuenta el número de elementos que coinciden con un filtro de búsqueda.

        Args:
            domains (list): Lista de criterios de filtro.

        Returns:
            int: Número de registros que coinciden con el filtro.
        """
        return self.api_client.client_execute_kw(self.model, 'search_count', domains = domains, action_data = action_data)

    def read(self, domains, action_data={}):
        """
        Obtiene los datos de elementos específicas por ID.

        Args:
            domains (list): Lista de IDs de las órdenes.
            action_data (dict, opcional): Campos específicos para recuperar.

        Returns:
            list: Datos de las órdenes especificadas.
        """
        return self.api_client.client_execute_kw(self.model, 'read', domains = domains, action_data = action_data)

    def create(self, action_data):
        print(action_data)
        """
        Crea un elemento.

        Args:
            action_data (dict): Datos para inicializar la creación.

        Returns:
            int: ID del elemento creado.
        """
        return self.api_client.client_execute_kw(self.model, 'create', action_data = action_data)

    def write(self, domains, action_data):
        """
        Actualiza uno o mas elementos.

        Args:
            domains (list): IDs de las órdenes a actualizar.
            action_data (dict): Campos y valores a actualizar.

        Returns:
            bool: Verdadero si la operación fue exitosa.
        """
        return self.api_client.client_execute_kw(self.model, 'write', domains = domains, action_data = action_data)

    def unlink(self, domains, action_data={}):
        """
        Elimina elementos.

        Args:
            domains (list): IDs de las órdenes a eliminar.

        Returns:
            bool: Verdadero si la operación fue exitosa.
        """
        return self.api_client.client_execute_kw(self.model, 'unlink', domains = domains, action_data = action_data)

    def action_method(self, action, domains, action_data={}):
        """
        Realiza una acción fuera de las definidas por defecto

        Args:
            action (str): Acción a realizar en odoo
            domains (list): IDs de las órdenes a actualizar.
            action_data (dict): Campos y valores a actualizar.

        Returns:
            bool: Verdadero si la operación fue exitosa.
        """
        return self.api_client.client_execute_kw(self.model,action, domains = domains, action_data = action_data)
