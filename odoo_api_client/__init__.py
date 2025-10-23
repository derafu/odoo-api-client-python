#
# Odoo: Cliente de API en Python.
# Copyright (C) Dinn Odoo <https://www.dinnodoo.com>
#

"""
Cliente de API para Odoo en Python.

Este paquete proporciona clases y utilidades para interactuar con la API
de Odoo mediante XML-RPC, facilitando operaciones CRUD y consultas en
modelos de Odoo.
"""

import time
import xmlrpc.client
from os import getenv
from typing import Any


class ApiClient:

    """
    Cliente para interactuar con una API de Odoo usando XML-RPC.

    :param str api_host: Host de la API. Si no se proporciona, se
        intentará obtener de una variable de entorno.
    :param str api_database: Base de datos de la API. Si no se
        proporciona, se intentará obtener de una variable de entorno.
    :param str api_user: Usuario de la API. Si no se proporciona,
        se intentará obtener de una variable de entorno.
    :param str api_password: Contraseña de la API. Si no se
        proporciona, se intentará obtener de una variable de entorno.
    """

    api_uid: int | None = None

    def __init__(
        self,
        api_host: str | None = None,
        api_database: str | None = None,
        api_user: str | None = None,
        api_password: str | None = None
    ) -> None:
        """Inicializa el cliente API con los detalles de conexión."""
        self.api_host = self.__validate_api_host(api_host)
        self.api_database = self.__validate_api_database(api_database)
        self.api_user = self.__validate_api_user(api_user)
        self.api_password = self.__validate_api_password(api_password)
        if self.api_uid is None:
            self.api_uid = self.__get_api_uid()
        self._api_xmlrpc = xmlrpc.client.ServerProxy(
            f'{self.api_host}/xmlrpc/2/object'
        )

    def __validate_api_host(self, api_host: str | None) -> str:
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

    def __validate_api_database(self, api_database: str | None) -> str:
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

    def __validate_api_user(self, api_user: str | None) -> str:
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

    def __validate_api_password(self, api_password: str | None) -> str:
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

    def __get_api_uid(self) -> Any:
        """
        Obtiene el UID del usuario de la API.

        :return: UID del usuario.
        :rtype: int
        :raises ApiException: Si hay un error al obtener el UID.
        """
        try:
            common = xmlrpc.client.ServerProxy(
                f'{self.api_host}/xmlrpc/2/common'
            )
            return common.authenticate(
                self.api_database, self.api_user,
                self.api_password, {}
            )
        except xmlrpc.client.ProtocolError as e:
            raise ApiException(
                f"Error de protocolo al realizar la solicitud "
                f"XML-RPC: {e!s}"
            ) from e
        except xmlrpc.client.Fault as e:
            raise ApiException(
                f"Error de protocolo al realizar la solicitud "
                f"XML-RPC: {e!s}"
            ) from e

    def client_execute_kw(
        self,
        model: str,
        action: str,
        domains: list | None = None,
        action_data: dict | list | None = None
    ) -> Any:
        """
        Ejecuta una acción en el modelo especificado de la API.

        :param str model: Nombre del modelo en el que se ejecutará
            la acción.
        :param str action: Acción a ejecutar en el modelo.
        :param list domains: Dominios para filtrar los datos
            (opcional).
        :param dict action_data: Datos adicionales para la acción
            (opcional).
        :return: Resultado de la acción ejecutada.
        :rtype: Varies
        :raises ApiException: Si los argumentos no son válidos o si
            hay un error en la ejecución.
        """
        if domains is None:
            domains = []
        if action_data is None:
            action_data = {}
        #tiempo de espera para evitar error 429
        time.sleep(2)
        if (not isinstance(model, str) or not isinstance(action, str)
                or not isinstance(domains, list)):
            raise ApiException(
                "Los argumentos 'model', 'action' y 'domains' deben "
                "ser de tipo str, str y list respectivamente."
            )
        if (action_data is not None and not
                (isinstance(action_data, dict)
                 or isinstance(action_data, list))):
            raise ApiException(
                "El argumento 'action_data' debe ser un diccionario "
                "o una lista de elementos."
            )
        try:
            if action == 'create':
                return self._api_xmlrpc.execute_kw(
                    self.api_database, self.api_uid,
                    self.api_password, model, action, action_data
                )
            elif action == 'create_context':
                return self._api_xmlrpc.execute_kw(
                    self.api_database, self.api_uid,
                    self.api_password, model, 'create',
                    domains, action_data
                )
            else:
                if len(domains) == 0:
                    raise ApiException(
                        "El argumento 'domains' no debe ser una "
                        "lista vacía."
                    )
                parameters: list[Any] = [domains]
                if action == 'write':
                    if not isinstance(action_data, dict):
                        raise ApiException(
                            "Para la acción 'write', 'action_data' debe "
                            "ser un diccionario."
                        )
                    parameters.append(action_data)
                    return self._api_xmlrpc.execute_kw(
                        self.api_database, self.api_uid,
                        self.api_password, model, action,
                        parameters
                    )
                return self._api_xmlrpc.execute_kw(
                    self.api_database, self.api_uid,
                    self.api_password, model, action,
                    parameters, action_data
                )
        except xmlrpc.client.Fault as e:
            raise ApiException(
                f'Error al ejecutar la petición al modelo {model}. '
                f'Código de error {e.faultCode}. Error '
                f'{e.faultString}', code = e.faultCode
            ) from e
        except ValueError as e:
            raise ApiException(
                f'Error al ejecutar la petición al modelo {model}. '
                f'Error: {e!s}'
            ) from e
        except xmlrpc.client.ProtocolError as e:
            raise ApiException(
                f"Error de protocolo al realizar la solicitud "
                f"XML-RPC: {e!s}"
            ) from e


class ApiException(Exception):

    """
    Excepción personalizada para errores en el cliente de la API.

    :param str message: Mensaje de error.
    :param int code: Código de error (opcional).
    :param dict params: Parámetros adicionales del error (opcional).
    """

    def __init__(
        self,
        message: str,
        code: int | None = None,
        params: dict | None = None
    ) -> None:
        """
        Inicializa la excepción.

        Configura el mensaje, código y parámetros adicionales.
        """
        self.message = message
        self.code = code
        self.params = params
        super().__init__(message)

    def __str__(self) -> str:
        """
        Devuelve una representación en cadena del error.

        Proporciona un contexto claro del problema ocurrido. Esta
        representación incluye el prefijo "[Odoo]", seguido del
        código de error si está presente, y el mensaje de error.

        Si se especifica un código de error, el formato será:
        "[Odoo] Error {code}: {message}"

        Si no se especifica un código de error, el formato será:
        "[Odoo] {message}"

        :return: Una cadena que representa el error de una manera
            clara y concisa.
        """
        if self.code is not None:
            return f"[Odoo] Error {self.code}: {self.message}"
        else:
            return f"[Odoo] {self.message}"

class ApiBase:

    """
    Clase base para las clases que consumen la API (wrappers).

    :param str api_host: Host de la API.
    :param str api_database: Base de datos de la API.
    :param str api_user: Usuario de la API.
    :param str api_password: Contraseña de la API.
    """

    model: str | None = None

    def __init__(
        self,
        api_host: str | None = None,
        api_database: str | None = None,
        api_user: str | None = None,
        api_password: str | None = None
    ) -> None:
        """
        Inicializa la base de la API.

        Configura los detalles de conexión y autenticación.
        """
        self.client = ApiClient(
            api_host, api_database, api_user, api_password
        )

    def search(
        self,
        domains: list,
        action_data: dict | None = None
    ) -> list:
        """
        Realiza una búsqueda en el modelo especificado de la API.

        :param list domains: Dominios para filtrar los datos.
        :param dict action_data: Datos adicionales para la acción
            (opcional).
        :return: Resultado de la búsqueda.
        :rtype: list
        """
        if action_data is None:
            action_data = {}
        if not self.model:
            raise ApiException('El modelo no está definido')
        return self.client.client_execute_kw(
            self.model, 'search',
            domains = domains, action_data = action_data
        )

    def search_read(
        self,
        domains: list,
        action_data: dict | None = None
    ) -> list:
        """
        Realiza una búsqueda y devuelve los registros leídos.

        :param list domains: Dominios para filtrar los datos.
        :param dict action_data: Datos adicionales para la acción
            (opcional).
        :return: Registros leídos.
        :rtype: list
        """
        if action_data is None:
            action_data = {}
        if not self.model:
            raise ApiException('El modelo no está definido')
        return self.client.client_execute_kw(
            self.model, 'search_read',
            domains = domains, action_data = action_data
        )

    def search_count(
        self,
        domains: list,
        action_data: dict | None = None
    ) -> int:
        """
        Cuenta registros que cumplen los dominios especificados.

        :param list domains: Dominios para filtrar los datos.
        :param dict action_data: Datos adicionales para la acción
            (opcional).
        :return: Número de registros encontrados.
        :rtype: int
        """
        if action_data is None:
            action_data = {}
        if not self.model:
            raise ApiException('El modelo no está definido')
        return self.client.client_execute_kw(
            self.model, 'search_count',
            domains = domains, action_data = action_data
        )

    def read(
        self,
        domains: list,
        action_data: dict | None = None
    ) -> list:
        """
        Lee los registros especificados del modelo.

        :param list domains: Dominios para filtrar los datos.
        :param dict action_data: Datos adicionales para la acción
            (opcional).
        :return: Registros leídos.
        :rtype: list
        """
        if action_data is None:
            action_data = {}
        if not self.model:
            raise ApiException('El modelo no está definido')
        return self.client.client_execute_kw(
            self.model, 'read',
            domains = domains, action_data = action_data
        )

    def create(self, action_data: dict | list) -> int:
        """
        Crea un nuevo registro en el modelo.

        :param dict action_data: Datos del nuevo registro.
        :return: ID del registro creado.
        :rtype: int
        """
        if not self.model:
            raise ApiException('El modelo no está definido')
        return self.client.client_execute_kw(
            self.model, 'create', action_data = action_data
        )

    def write(self, domains: list, action_data: dict) -> bool:
        """
        Actualiza los registros especificados del modelo.

        :param list domains: Dominios para identificar los registros
            a actualizar.
        :param dict action_data: Datos a actualizar en los registros.
        :return: True si la actualización fue exitosa, False en caso
            contrario.
        :rtype: bool
        """
        if not self.model:
            raise ApiException('El modelo no está definido')
        return self.client.client_execute_kw(
            self.model, 'write',
            domains = domains, action_data = action_data
        )

    def unlink(
        self,
        domains: list,
        action_data: dict | None = None
    ) -> bool:
        """
        Elimina los registros especificados del modelo.

        :param list domains: Dominios para identificar los registros
            a eliminar.
        :param dict action_data: Datos adicionales para la acción
            (opcional).
        :return: True si la eliminación fue exitosa, False en caso
            contrario.
        :rtype: bool
        """
        if action_data is None:
            action_data = {}
        if not self.model:
            raise ApiException('El modelo no está definido')
        return self.client.client_execute_kw(
            self.model, 'unlink',
            domains = domains, action_data = action_data
        )

    def action_method(
        self,
        action: str,
        domains: list,
        action_data: dict | None = None
    ) -> Any:
        """
        Ejecuta una acción personalizada en el modelo especificado.

        :param str action: Acción a ejecutar en el modelo.
        :param list domains: Dominios para filtrar los datos.
        :param dict action_data: Datos adicionales para la acción
            (opcional).
        :return: Resultado de la acción ejecutada.
        :rtype: Varies
        """
        if action_data is None:
            action_data = {}
        if not self.model:
            raise ApiException('El modelo no está definido')
        return self.client.client_execute_kw(
            self.model, action,
            domains = domains, action_data = action_data
        )
