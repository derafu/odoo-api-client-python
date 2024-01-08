#!/usr/bin/python3
# -*- coding: utf-8 -*-

import xmlrpc.client

from .exceptions import OdooApiException


class ApiClientOdoo:
    """
    Clase para interactuar con la API de Odoo mediante XML-RPC.

    Atributos:
        _api_host (str): Host de la API de Odoo.
        _api_database (str): Nombre de la base de datos de Odoo.
        _api_user (str): Usuario de la API de Odoo.
        _api_password (str): Contraseña del usuario de la API.
        _api_uid (int): UID del usuario autenticado.
        _api_xmlrpc (ServerProxy): Proxy del servidor para realizar llamadas XML-RPC.
    """
    _api_host = None
    _api_database = None
    _api_user = None
    _api_password = None
    _api_uid = None

    def __init__(self, api_host: str, api_database: str, api_user: str, api_password: str):
        """
        Inicializa la conexión con la API de Odoo.

        Args:
            api_host (str): Host de la API de Odoo.
            api_database (str): Nombre de la base de datos de Odoo.
            api_user (str): Usuario de la API de Odoo.
            api_password (str): Contraseña del usuario de la API.
        """
        self._api_host = api_host
        self._api_database = api_database
        self._api_user = api_user
        self._api_password = api_password
        if self._api_uid is None:
            self._api_uid = self.__get_api_uid()
        self._api_xmlrpc = xmlrpc.client.ServerProxy(f'{self._api_host}/xmlrpc/2/object')

    def __get_api_uid(self) -> int:
        """
        Obtiene el UID para autenticación.

        Returns:
            int: UID del usuario autenticado.

        Raises:
            OdooApiException: Si hay un error al obtener el UID.
        """
        try:
            common = xmlrpc.client.ServerProxy(f'{self._api_host}/xmlrpc/2/common')
            return common.authenticate(self._api_database, self._api_user, self._api_password, {})
        except OdooApiException as e:
            raise OdooApiException(f'Error al obtener UID: {e}')

    def client_execute_kw(self, model: str, action: str, domains = [], action_data = {}):
        """
        Ejecuta una acción específica en la API de Odoo para un modelo dado.

        Args:
            model (str): Modelo de Odoo sobre el cual se ejecutará la acción.
            action (str): Acción a realizar, como 'search_read', 'create', 'write', 'unlink'.
            domains (list): Parámetros para filtrar las consultas o criterios de búsqueda.
            action_data (dict, opcional): Datos para acciones como de filtrado de campos, limites, paginación o actualizar/crear registros.

        Returns:
            list: Resultado de la acción ejecutada en la API de Odoo.

        Raises:
            OdooApiException: Si ocurre un error al realizar la acción en la API.
            ValueError: Si los argumentos no son del tipo esperado.
        """
        if not isinstance(model, str) or not isinstance(action, str) or not isinstance(domains, list):
            raise OdooApiException("Los argumentos 'model', 'action' y 'domains' deben ser de tipo str, str y list respectivamente.")
        if action_data is not None and not (isinstance(action_data, dict) or isinstance(action_data, list)):
            raise OdooApiException("El argumento 'action_data' debe ser un diccionario o una lista de elementos.")

        try:
            if action == 'create':
                return self._api_xmlrpc.execute_kw(self._api_database, self._api_uid, self._api_password, model, action, action_data)
            else:
                if len(domains) == 0:
                    raise OdooApiException("El argumento 'domains' no debe ser una lista vacía.")
                parameters = [domains]
                if action == 'write':
                    parameters.append(action_data)
                    return self._api_xmlrpc.execute_kw(self._api_database, self._api_uid, self._api_password, model, action, parameters)
                return self._api_xmlrpc.execute_kw(self._api_database, self._api_uid, self._api_password, model, action, parameters, action_data)
        except xmlrpc.client.Fault as e:
            raise OdooApiException(f'Error al ejecutar la petición al modelo {model}. Código de error {e.faultCode}. Error {e.faultString}')
