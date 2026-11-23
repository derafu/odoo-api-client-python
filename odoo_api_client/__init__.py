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
from collections.abc import Mapping, Sequence
from os import getenv
from typing import TypeIs

type OdooValue = (
    bool | int | float | str | list[OdooValue] | dict[str, OdooValue] | None
)
"""
Valor entregado por Odoo mediante XML-RPC.

Los campos vacíos llegan como ``False`` y los many2one como
``[id, nombre]``.
"""

type OdooRecord = dict[str, OdooValue]
"""Registro de Odoo: diccionario con el nombre del campo y su valor."""

type OdooParam = (
    bool
    | int
    | float
    | str
    | Sequence[OdooParam]
    | Mapping[str, OdooParam]
    | None
)
"""Valor que se puede enviar a Odoo mediante XML-RPC."""

type OdooDomain = Sequence[OdooParam]
"""Dominio de búsqueda (``[['campo', '=', valor]]``) o listado de IDs."""

type OdooKwargs = Mapping[str, OdooParam]
"""Argumentos con nombre de una acción (``fields``, ``limit``, etc.)."""


def _is_list(value: object) -> TypeIs[list[object]]:
    """
    Indica si un valor sin tipo conocido es una lista.

    :param object value: Valor a revisar.
    :return: Si el valor es una lista.
    :rtype: bool
    """
    return isinstance(value, list)


def _is_dict(value: object) -> TypeIs[dict[object, object]]:
    """
    Indica si un valor sin tipo conocido es un diccionario.

    :param object value: Valor a revisar.
    :return: Si el valor es un diccionario.
    :rtype: bool
    """
    return isinstance(value, dict)


def _is_int(value: object) -> TypeIs[int]:
    """
    Indica si un valor es un entero (``bool`` no se considera entero).

    :param object value: Valor a revisar.
    :return: Si el valor es un entero.
    :rtype: bool
    """
    return isinstance(value, int) and not isinstance(value, bool)


def _to_odoo_value(value: object) -> OdooValue:
    """
    Valida una respuesta de XML-RPC y la entrega con su tipo.

    :param object value: Respuesta de Odoo.
    :return: La misma respuesta, con tipo.
    :rtype: OdooValue
    :raises ApiException: Si la respuesta contiene un valor que Odoo no
        entrega mediante XML-RPC.
    """
    if value is None or isinstance(value, bool | int | float | str):
        return value
    if _is_list(value):
        return [_to_odoo_value(item) for item in value]
    if _is_dict(value):
        record: OdooRecord = {}
        for key, item in value.items():
            if not isinstance(key, str):
                raise ApiException(
                    'Odoo entregó un registro con un campo que no es texto.'
                )
            record[key] = _to_odoo_value(item)
        return record
    raise ApiException(
        f'Odoo entregó un valor de tipo no soportado: {type(value).__name__}.'
    )


def _to_xmlrpc(value: OdooParam) -> OdooValue:
    """
    Convierte un valor a enviar a Odoo a listas y diccionarios.

    XML-RPC solo envía listas, tuplas y diccionarios, por lo que otras
    secuencias o mapeos se convierten.

    :param OdooParam value: Valor a enviar.
    :return: El valor con listas y diccionarios.
    :rtype: OdooValue
    """
    if value is None or isinstance(value, bool | int | float | str):
        return value
    if isinstance(value, Mapping):
        return {key: _to_xmlrpc(item) for key, item in value.items()}
    return [_to_xmlrpc(item) for item in value]


def many2one_id(value: OdooValue) -> int | None:
    """
    Obtiene el ID de un campo many2one de Odoo.

    :param OdooValue value: Valor del campo (``[id, nombre]`` o
        ``False`` si está vacío).
    :return: ID del registro relacionado, o None si el campo está
        vacío.
    :rtype: int | None
    """
    if isinstance(value, list) and value and _is_int(value[0]):
        return value[0]
    return None


def many2one_name(value: OdooValue) -> str | None:
    """
    Obtiene el nombre de un campo many2one de Odoo.

    :param OdooValue value: Valor del campo (``[id, nombre]`` o
        ``False`` si está vacío).
    :return: Nombre del registro relacionado, o None si el campo está
        vacío.
    :rtype: str | None
    """
    if isinstance(value, list) and len(value) > 1:
        name = value[1]
        if isinstance(name, str):
            return name
    return None


def record_id(record: OdooRecord) -> int:
    """
    Obtiene el ID de un registro de Odoo.

    :param OdooRecord record: Registro leído desde Odoo.
    :return: ID del registro.
    :rtype: int
    :raises ApiException: Si el registro no tiene un ID válido.
    """
    value = record.get('id')
    if _is_int(value):
        return value
    raise ApiException('El registro de Odoo no tiene un ID válido.')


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
        api_password: str | None = None,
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

    def __get_api_uid(self) -> int:
        """
        Obtiene el UID del usuario de la API.

        :return: UID del usuario.
        :rtype: int
        :raises ApiException: Si hay un error al obtener el UID o si
            Odoo rechaza las credenciales.
        """
        try:
            common = xmlrpc.client.ServerProxy(
                f'{self.api_host}/xmlrpc/2/common'
            )
            api_uid: object = common.authenticate(
                self.api_database, self.api_user, self.api_password, {}
            )
        except xmlrpc.client.ProtocolError as e:
            raise ApiException(
                f'Error de protocolo al realizar la solicitud XML-RPC: {e!s}'
            ) from e
        except xmlrpc.client.Fault as e:
            raise ApiException(
                f'Error de protocolo al realizar la solicitud XML-RPC: {e!s}'
            ) from e
        # Odoo entrega False cuando el usuario o la contraseña no son
        # válidos.
        if not _is_int(api_uid):
            raise ApiException(
                'No fue posible autenticar en Odoo: revisar la base de '
                'datos, el usuario y la contraseña de la API.'
            )
        return api_uid

    def _execute_kw(
        self, model: str, method: str, *arguments: OdooParam
    ) -> OdooValue:
        """
        Ejecuta un método de un modelo mediante XML-RPC.

        :param str model: Nombre del modelo.
        :param str method: Método del modelo a ejecutar.
        :param arguments: Argumentos de ``execute_kw`` después del
            método (argumentos posicionales y con nombre del método).
        :return: Respuesta de Odoo.
        :rtype: OdooValue
        """
        result: object = self._api_xmlrpc.execute_kw(
            self.api_database,
            self.api_uid,
            self.api_password,
            model,
            method,
            *[_to_xmlrpc(argument) for argument in arguments],
        )
        return _to_odoo_value(result)

    def client_execute_kw(
        self,
        model: str,
        action: str,
        domains: OdooDomain | None = None,
        action_data: OdooKwargs | OdooDomain | None = None,
    ) -> OdooValue:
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
        :rtype: OdooValue
        :raises ApiException: Si los argumentos no son válidos, si
            hay un error en la ejecución o si la respuesta de Odoo no
            es válida.
        """
        if domains is None:
            domains = []
        if action_data is None:
            action_data = {}
        # Tiempo de espera para evitar el error 429.
        time.sleep(2)
        if action not in {'create', 'create_context'}:
            if len(domains) == 0:
                raise ApiException(
                    "El argumento 'domains' no debe ser una lista vacía."
                )
            if action == 'write' and not isinstance(action_data, Mapping):
                raise ApiException(
                    "Para la acción 'write', 'action_data' debe ser un "
                    'diccionario.'
                )
        try:
            if action == 'create':
                return self._execute_kw(model, action, action_data)
            if action == 'create_context':
                return self._execute_kw(model, 'create', domains, action_data)
            if action == 'write':
                return self._execute_kw(model, action, [domains, action_data])
            return self._execute_kw(model, action, [domains], action_data)
        except xmlrpc.client.Fault as e:
            raise ApiException(
                f'Error al ejecutar la petición al modelo {model}. '
                f'Código de error {e.faultCode}. Error '
                f'{e.faultString}',
                code=e.faultCode,
            ) from e
        except ValueError as e:
            raise ApiException(
                f'Error al ejecutar la petición al modelo {model}. '
                f'Error: {e!s}'
            ) from e
        except xmlrpc.client.ProtocolError as e:
            raise ApiException(
                f'Error de protocolo al realizar la solicitud XML-RPC: {e!s}'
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
        params: Mapping[str, object] | None = None,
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
            return f'[Odoo] Error {self.code}: {self.message}'
        else:
            return f'[Odoo] {self.message}'


def _unexpected_response(model: str, action: str) -> ApiException:
    """
    Crea el error para una respuesta de Odoo con un tipo inesperado.

    :param str model: Modelo consultado.
    :param str action: Acción ejecutada.
    :return: Excepción a lanzar.
    :rtype: ApiException
    """
    return ApiException(
        f"Odoo entregó una respuesta inesperada para '{action}' en el "
        f'modelo {model}.'
    )


def _as_records(value: OdooValue, model: str, action: str) -> list[OdooRecord]:
    """
    Valida que la respuesta de Odoo sea un listado de registros.

    :param OdooValue value: Respuesta de Odoo.
    :param str model: Modelo consultado.
    :param str action: Acción ejecutada.
    :return: Registros entregados por Odoo.
    :rtype: list[OdooRecord]
    :raises ApiException: Si la respuesta no es un listado de
        registros.
    """
    if not isinstance(value, list):
        raise _unexpected_response(model, action)
    records: list[OdooRecord] = []
    for item in value:
        if not isinstance(item, dict):
            raise _unexpected_response(model, action)
        records.append(item)
    return records


def _as_ids(value: OdooValue, model: str, action: str) -> list[int]:
    """
    Valida que la respuesta de Odoo sea un listado de IDs.

    :param OdooValue value: Respuesta de Odoo.
    :param str model: Modelo consultado.
    :param str action: Acción ejecutada.
    :return: IDs entregados por Odoo.
    :rtype: list[int]
    :raises ApiException: Si la respuesta no es un listado de IDs.
    """
    if not isinstance(value, list):
        raise _unexpected_response(model, action)
    ids: list[int] = []
    for item in value:
        if not _is_int(item):
            raise _unexpected_response(model, action)
        ids.append(item)
    return ids


def _as_int(value: OdooValue, model: str, action: str) -> int:
    """
    Valida que la respuesta de Odoo sea un entero.

    :param OdooValue value: Respuesta de Odoo.
    :param str model: Modelo consultado.
    :param str action: Acción ejecutada.
    :return: Entero entregado por Odoo.
    :rtype: int
    :raises ApiException: Si la respuesta no es un entero.
    """
    if not _is_int(value):
        raise _unexpected_response(model, action)
    return value


def _as_bool(value: OdooValue, model: str, action: str) -> bool:
    """
    Valida que la respuesta de Odoo sea un booleano.

    :param OdooValue value: Respuesta de Odoo.
    :param str model: Modelo consultado.
    :param str action: Acción ejecutada.
    :return: Booleano entregado por Odoo.
    :rtype: bool
    :raises ApiException: Si la respuesta no es un booleano.
    """
    if not isinstance(value, bool):
        raise _unexpected_response(model, action)
    return value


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
        api_password: str | None = None,
    ) -> None:
        """
        Inicializa la base de la API.

        Configura los detalles de conexión y autenticación.
        """
        self.client = ApiClient(api_host, api_database, api_user, api_password)

    def search(
        self, domains: OdooDomain, action_data: OdooKwargs | None = None
    ) -> list[int]:
        """
        Realiza una búsqueda en el modelo especificado de la API.

        :param list domains: Dominios para filtrar los datos.
        :param dict action_data: Datos adicionales para la acción
            (opcional).
        :return: IDs de los registros encontrados.
        :rtype: list[int]
        """
        if action_data is None:
            action_data = {}
        if not self.model:
            raise ApiException('El modelo no está definido')
        return _as_ids(
            self.client.client_execute_kw(
                self.model, 'search', domains=domains, action_data=action_data
            ),
            self.model,
            'search',
        )

    def search_read(
        self, domains: OdooDomain, action_data: OdooKwargs | None = None
    ) -> list[OdooRecord]:
        """
        Realiza una búsqueda y devuelve los registros leídos.

        :param list domains: Dominios para filtrar los datos.
        :param dict action_data: Datos adicionales para la acción
            (opcional).
        :return: Registros leídos.
        :rtype: list[OdooRecord]
        """
        if action_data is None:
            action_data = {}
        if not self.model:
            raise ApiException('El modelo no está definido')
        return _as_records(
            self.client.client_execute_kw(
                self.model,
                'search_read',
                domains=domains,
                action_data=action_data,
            ),
            self.model,
            'search_read',
        )

    def search_count(
        self, domains: OdooDomain, action_data: OdooKwargs | None = None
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
        return _as_int(
            self.client.client_execute_kw(
                self.model,
                'search_count',
                domains=domains,
                action_data=action_data,
            ),
            self.model,
            'search_count',
        )

    def read(
        self, domains: OdooDomain, action_data: OdooKwargs | None = None
    ) -> list[OdooRecord]:
        """
        Lee los registros especificados del modelo.

        :param list domains: IDs de los registros a leer.
        :param dict action_data: Datos adicionales para la acción
            (opcional).
        :return: Registros leídos.
        :rtype: list[OdooRecord]
        """
        if action_data is None:
            action_data = {}
        if not self.model:
            raise ApiException('El modelo no está definido')
        return _as_records(
            self.client.client_execute_kw(
                self.model, 'read', domains=domains, action_data=action_data
            ),
            self.model,
            'read',
        )

    def create(self, action_data: OdooDomain) -> int:
        """
        Crea un nuevo registro en el modelo.

        :param list action_data: Argumentos de ``create``: un listado
            con el diccionario de datos del nuevo registro.
        :return: ID del registro creado.
        :rtype: int
        """
        if not self.model:
            raise ApiException('El modelo no está definido')
        return _as_int(
            self.client.client_execute_kw(
                self.model, 'create', action_data=action_data
            ),
            self.model,
            'create',
        )

    def write(self, domains: OdooDomain, action_data: OdooKwargs) -> bool:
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
        return _as_bool(
            self.client.client_execute_kw(
                self.model, 'write', domains=domains, action_data=action_data
            ),
            self.model,
            'write',
        )

    def unlink(
        self, domains: OdooDomain, action_data: OdooKwargs | None = None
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
        return _as_bool(
            self.client.client_execute_kw(
                self.model, 'unlink', domains=domains, action_data=action_data
            ),
            self.model,
            'unlink',
        )

    def action_method(
        self,
        action: str,
        domains: OdooDomain,
        action_data: OdooKwargs | None = None,
    ) -> OdooValue:
        """
        Ejecuta una acción personalizada en el modelo especificado.

        :param str action: Acción a ejecutar en el modelo.
        :param list domains: Dominios para filtrar los datos.
        :param dict action_data: Datos adicionales para la acción
            (opcional).
        :return: Resultado de la acción ejecutada.
        :rtype: OdooValue
        """
        if action_data is None:
            action_data = {}
        if not self.model:
            raise ApiException('El modelo no está definido')
        return self.client.client_execute_kw(
            self.model, action, domains=domains, action_data=action_data
        )
