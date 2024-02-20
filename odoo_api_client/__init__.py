#
# Odoo: Cliente de API en Python.
# Copyright (C) Dinn Odoo <https://www.dinnodoo.com>
#

from abc import ABC
from os import getenv
import xmlrpc.client
import time

class ApiClient:
    """
    Cliente para interactuar con una API de Odoo usando XML-RPC.

    :param str api_host: Host de la API. Si no se proporciona, se intentará obtener de una variable de entorno.
    :param str api_database: Base de datos de la API. Si no se proporciona, se intentará obtener de una variable de entorno.
    :param str api_user: Usuario de la API. Si no se proporciona, se intentará obtener de una variable de entorno.
    :param str api_password: Contraseña de la API. Si no se proporciona, se intentará obtener de una variable de entorno.
    """
    api_uid = None

    def __init__(self, api_host = None, api_database = None, api_user = None, api_password = None):
        """
        Inicializa el cliente API con los detalles de conexión y autenticación.
        """
        self.api_host = self.__validate_api_host(api_host)
        self.api_database = self.__validate_api_database(api_database)
        self.api_user = self.__validate_api_user(api_user)
        self.api_password = self.__validate_api_password(api_password)
        if self.api_uid is None:
            self.api_uid = self.__get_api_uid()
        self._api_xmlrpc = xmlrpc.client.ServerProxy(f'{self.api_host}/xmlrpc/2/object')

    def __validate_api_host(self, api_host):
        """
        Valida y retorna el host de la API.

        :param str api_host: Host de la API a validar.
        :return: Host validado.
        :rtype: str
        :raises ApiException: Si el host no es válido o está ausente.
        """
        api_host = api_host or getenv('ODOO_API_HOST')
        if not api_host:
            raise ApiException('ODOO_API_HOST missing')
        return api_host.strip()

    def __validate_api_database(self, api_database):
        """
        Valida y retorna el nombre de la base de datos de la API.

        :param str api_database: Nombre de la base de datos a validar.
        :return: Nombre de la base de datos validado.
        :rtype: str
        :raises ApiException: Si la base de datos no es válida o está ausente.
        """
        api_database = api_database or getenv('ODOO_API_DATABASE')
        if not api_database:
            raise ApiException('ODOO_API_DATABASE missing')
        return api_database.strip()

    def __validate_api_user(self, api_user):
        """
        Valida y retorna el usuario de la API.

        :param str api_user: Usuario de la API a validar.
        :return: Usuario validado.
        :rtype: str
        :raises ApiException: Si el usuario no es válido o está ausente.
        """
        api_user = api_user or getenv('ODOO_API_USER')
        if not api_user:
            raise ApiException('ODOO_API_USER missing')
        return api_user.strip()

    def __validate_api_password(self, api_password):
        """
        Valida y retorna la contraseña de la API.

        :param str api_password: Contraseña de la API a validar.
        :return: Contraseña validada.
        :rtype: str
        :raises ApiException: Si la contraseña no es válida o está ausente.
        """
        api_password = api_password or getenv('ODOO_API_PASSWORD')
        if not api_password:
            raise ApiException('ODOO_API_PASSWORD missing')
        return api_password.strip()

    def __get_api_uid(self):
        """
        Obtiene el UID del usuario de la API.

        :return: UID del usuario.
        :rtype: int
        :raises ApiException: Si hay un error al obtener el UID.
        """
        try:
            common = xmlrpc.client.ServerProxy(f'{self.api_host}/xmlrpc/2/common')
            return common.authenticate(self.api_database, self.api_user, self.api_password, {})
        except xmlrpc.client.ProtocolError as e:
            raise ApiException(f"Error de protocolo al realizar la solicitud XML-RPC: {str(e)}")
        except xmlrpc.client.Fault as e:
            raise ApiException(f"Error de protocolo al realizar la solicitud XML-RPC: {str(e)}")

    def client_execute_kw(self, model, action, domains = [], action_data = {}):
        """
        Ejecuta una acción en el modelo especificado de la API.

        :param str model: Nombre del modelo en el que se ejecutará la acción.
        :param str action: Acción a ejecutar en el modelo.
        :param list domains: Dominios para filtrar los datos (opcional).
        :param dict action_data: Datos adicionales para la acción (opcional).
        :return: Resultado de la acción ejecutada.
        :rtype: Varies
        :raises ApiException: Si los argumentos no son válidos o si hay un error en la ejecución.
        """
        #tiempo de espera para evitar error 429
        time.sleep(2)
        if not isinstance(model, str) or not isinstance(action, str) or not isinstance(domains, list):
            raise ApiException("Los argumentos 'model', 'action' y 'domains' deben ser de tipo str, str y list respectivamente.")
        if action_data is not None and not (isinstance(action_data, dict) or isinstance(action_data, list)):
            raise ApiException("El argumento 'action_data' debe ser un diccionario o una lista de elementos.")
        try:
            if action == 'create':
                return self._api_xmlrpc.execute_kw(self.api_database, self.api_uid, self.api_password, model, action, action_data)
            elif action == 'create_context':
                return self._api_xmlrpc.execute_kw(self.api_database, self.api_uid, self.api_password, model, 'create', domains, action_data)
            else:
                if len(domains) == 0:
                    raise ApiException("El argumento 'domains' no debe ser una lista vacía.")
                parameters = [domains]
                if action == 'write':
                    parameters.append(action_data)
                    return self._api_xmlrpc.execute_kw(self.api_database, self.api_uid, self.api_password, model, action, parameters)
                return self._api_xmlrpc.execute_kw(self.api_database, self.api_uid, self.api_password, model, action, parameters, action_data)
        except xmlrpc.client.Fault as e:
            raise ApiException(f'Error al ejecutar la petición al modelo {model}. Código de error {e.faultCode}. Error {e.faultString}', code = e.faultCode)
        except ValueError as e:
            raise ApiException(f'Error al ejecutar la petición al modelo {model}. Error: {str(e)}')
        except xmlrpc.client.ProtocolError as e:
            raise ApiException(f"Error de protocolo al realizar la solicitud XML-RPC: {str(e)}")


class ApiException(Exception):
    """
    Excepción personalizada para errores en el cliente de la API.

    :param str message: Mensaje de error.
    :param int code: Código de error (opcional).
    :param dict params: Parámetros adicionales del error (opcional).
    """
    def __init__(self, message, code = None, params = None):
        """
        Inicializa la excepción con el mensaje, código y parámetros adicionales.
        """
        self.message = message
        self.code = code
        self.params = params
        super().__init__(message)

    def __str__(self):
        """
        Devuelve una representación en cadena del error, proporcionando un contexto claro
        del problema ocurrido. Esta representación incluye el prefijo "[Odoo]",
        seguido del código de error si está presente, y el mensaje de error.

        Si se especifica un código de error, el formato será:
        "[Odoo] Error {code}: {message}"

        Si no se especifica un código de error, el formato será:
        "[Odoo] {message}"

        :return: Una cadena que representa el error de una manera clara y concisa.
        """
        if self.code is not None:
            return f"[Odoo] Error {self.code}: {self.message}"
        else:
            return f"[Odoo] {self.message}"

class ApiBase(ABC):
    """
    Clase base para las clases que consumen la API (wrappers).

    :param str api_host: Host de la API.
    :param str api_database: Base de datos de la API.
    :param str api_user: Usuario de la API.
    :param str api_password: Contraseña de la API.
    """
    model = None

    def __init__(self, api_host = None, api_database = None, api_user = None, api_password = None):
        """
        Inicializa la base de la API con los detalles de conexión y autenticación.
        """
        self.client = ApiClient(api_host, api_database, api_user, api_password)

    def search(self, domains, action_data={}):
        """
        Realiza una búsqueda en el modelo especificado de la API.

        :param list domains: Dominios para filtrar los datos.
        :param dict action_data: Datos adicionales para la acción (opcional).
        :return: Resultado de la búsqueda.
        :rtype: list
        """
        return self.client.client_execute_kw(self.model, 'search', domains = domains, action_data = action_data)

    def search_read(self, domains, action_data={}):
        """
        Realiza una búsqueda en el modelo y devuelve los registros leídos.

        :param list domains: Dominios para filtrar los datos.
        :param dict action_data: Datos adicionales para la acción (opcional).
        :return: Registros leídos.
        :rtype: list
        """
        return self.client.client_execute_kw(self.model, 'search_read', domains = domains, action_data = action_data)

    def search_count(self, domains, action_data={}):
        """
        Cuenta el número de registros que cumplen con los dominios especificados.

        :param list domains: Dominios para filtrar los datos.
        :param dict action_data: Datos adicionales para la acción (opcional).
        :return: Número de registros encontrados.
        :rtype: int
        """
        return self.client.client_execute_kw(self.model, 'search_count', domains = domains, action_data = action_data)

    def read(self, domains, action_data={}):
        """
        Lee los registros especificados del modelo.

        :param list domains: Dominios para filtrar los datos.
        :param dict action_data: Datos adicionales para la acción (opcional).
        :return: Registros leídos.
        :rtype: list
        """
        return self.client.client_execute_kw(self.model, 'read', domains = domains, action_data = action_data)

    def create(self, action_data):
        """
        Crea un nuevo registro en el modelo.

        :param dict action_data: Datos del nuevo registro.
        :return: ID del registro creado.
        :rtype: int
        """
        return self.client.client_execute_kw(self.model, 'create', action_data = action_data)

    def write(self, domains, action_data):
        """
        Actualiza los registros especificados del modelo.

        :param list domains: Dominios para identificar los registros a actualizar.
        :param dict action_data: Datos a actualizar en los registros.
        :return: True si la actualización fue exitosa, False en caso contrario.
        :rtype: bool
        """
        return self.client.client_execute_kw(self.model, 'write', domains = domains, action_data = action_data)

    def unlink(self, domains, action_data={}):
        """
        Elimina los registros especificados del modelo.

        :param list domains: Dominios para identificar los registros a eliminar.
        :param dict action_data: Datos adicionales para la acción (opcional).
        :return: True si la eliminación fue exitosa, False en caso contrario.
        :rtype: bool
        """
        return self.client.client_execute_kw(self.model, 'unlink', domains = domains, action_data = action_data)

    def action_method(self, action, domains, action_data={}):
        """
        Ejecuta una acción personalizada en el modelo especificado.

        :param str action: Acción a ejecutar en el modelo.
        :param list domains: Dominios para filtrar los datos.
        :param dict action_data: Datos adicionales para la acción (opcional).
        :return: Resultado de la acción ejecutada.
        :rtype: Varies
        """
        return self.client.client_execute_kw(self.model,action, domains = domains, action_data = action_data)
