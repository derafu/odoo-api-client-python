"""
Odoo API client for Python.

This package provides classes and utilities to interact with the Odoo
API through XML-RPC, making CRUD operations and queries on Odoo models
easier.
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
Value returned by Odoo through XML-RPC.

Empty fields arrive as ``False`` and many2one fields as
``[id, name]``.
"""

type OdooRecord = dict[str, OdooValue]
"""Odoo record: a dictionary mapping each field name to its value."""

type OdooParam = (
    bool
    | int
    | float
    | str
    | Sequence[OdooParam]
    | Mapping[str, OdooParam]
    | None
)
"""Value that can be sent to Odoo through XML-RPC."""

type OdooDomain = Sequence[OdooParam]
"""Search domain (``[['field', '=', value]]``) or list of IDs."""

type OdooKwargs = Mapping[str, OdooParam]
"""Keyword arguments of an action (``fields``, ``limit``, etc.)."""


def _is_list(value: object) -> TypeIs[list[object]]:
    """
    Check whether a value of unknown type is a list.

    :param object value: Value to check.
    :return: Whether the value is a list.
    :rtype: bool
    """
    return isinstance(value, list)


def _is_dict(value: object) -> TypeIs[dict[object, object]]:
    """
    Check whether a value of unknown type is a dictionary.

    :param object value: Value to check.
    :return: Whether the value is a dictionary.
    :rtype: bool
    """
    return isinstance(value, dict)


def _is_int(value: object) -> TypeIs[int]:
    """
    Check whether a value is an integer (``bool`` does not count).

    :param object value: Value to check.
    :return: Whether the value is an integer.
    :rtype: bool
    """
    return isinstance(value, int) and not isinstance(value, bool)


def _to_odoo_value(value: object) -> OdooValue:
    """
    Validate an XML-RPC response and return it typed.

    :param object value: Response from Odoo.
    :return: The same response, typed.
    :rtype: OdooValue
    :raises OdooApiError: If the response contains a value that Odoo
        does not send through XML-RPC.
    """
    if value is None or isinstance(value, bool | int | float | str):
        return value
    if _is_list(value):
        return [_to_odoo_value(item) for item in value]
    if _is_dict(value):
        record: OdooRecord = {}
        for key, item in value.items():
            if not isinstance(key, str):
                raise OdooApiError(
                    'Odoo entregó un registro con un campo que no es texto.'
                )
            record[key] = _to_odoo_value(item)
        return record
    raise OdooApiError(
        f'Odoo entregó un valor de tipo no soportado: {type(value).__name__}.'
    )


def _to_xmlrpc(value: OdooParam) -> OdooValue:
    """
    Convert a value to send to Odoo into lists and dictionaries.

    XML-RPC only sends lists, tuples and dictionaries, so other
    sequences or mappings are converted.

    :param OdooParam value: Value to send.
    :return: The value with lists and dictionaries.
    :rtype: OdooValue
    """
    if value is None or isinstance(value, bool | int | float | str):
        return value
    if isinstance(value, Mapping):
        return {key: _to_xmlrpc(item) for key, item in value.items()}
    return [_to_xmlrpc(item) for item in value]


def many2one_id(value: OdooValue) -> int | None:
    """
    Get the ID of an Odoo many2one field.

    :param OdooValue value: Field value (``[id, name]``, or ``False``
        if empty).
    :return: ID of the related record, or None if the field is empty.
    :rtype: int | None
    """
    if isinstance(value, list) and value and _is_int(value[0]):
        return value[0]
    return None


def many2one_name(value: OdooValue) -> str | None:
    """
    Get the name of an Odoo many2one field.

    :param OdooValue value: Field value (``[id, name]``, or ``False``
        if empty).
    :return: Name of the related record, or None if the field is
        empty.
    :rtype: str | None
    """
    if isinstance(value, list) and len(value) > 1:
        name = value[1]
        if isinstance(name, str):
            return name
    return None


def record_id(record: OdooRecord) -> int:
    """
    Get the ID of an Odoo record.

    :param OdooRecord record: Record read from Odoo.
    :return: Record ID.
    :rtype: int
    :raises OdooApiError: If the record does not have a valid ID.
    """
    value = record.get('id')
    if _is_int(value):
        return value
    raise OdooApiError('El registro de Odoo no tiene un ID válido.')


class ApiClient:

    """
    Client to interact with an Odoo API using XML-RPC.

    :param str api_host: API host. If not provided, the client tries
        to read it from an environment variable.
    :param str api_database: API database. If not provided, the
        client tries to read it from an environment variable.
    :param str api_user: API user. If not provided, the client tries
        to read it from an environment variable.
    :param str api_password: API password. If not provided, the
        client tries to read it from an environment variable.
    """

    api_uid: int | None = None

    def __init__(
        self,
        api_host: str | None = None,
        api_database: str | None = None,
        api_user: str | None = None,
        api_password: str | None = None,
    ) -> None:
        """Initialize the API client with the connection details."""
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
        Validate and return the API host.

        :param str api_host: API host to validate.
        :return: Validated host.
        :rtype: str
        :raises OdooApiError: If the host is invalid or missing.
        """
        api_host = api_host or getenv('ODOO_API_HOST')
        if not api_host:
            raise OdooApiError('ODOO_API_HOST missing')
        return api_host.strip()

    def __validate_api_database(self, api_database: str | None) -> str:
        """
        Validate and return the API database name.

        :param str api_database: Database name to validate.
        :return: Validated database name.
        :rtype: str
        :raises OdooApiError: If the database is invalid or missing.
        """
        api_database = api_database or getenv('ODOO_API_DATABASE')
        if not api_database:
            raise OdooApiError('ODOO_API_DATABASE missing')
        return api_database.strip()

    def __validate_api_user(self, api_user: str | None) -> str:
        """
        Validate and return the API user.

        :param str api_user: API user to validate.
        :return: Validated user.
        :rtype: str
        :raises OdooApiError: If the user is invalid or missing.
        """
        api_user = api_user or getenv('ODOO_API_USER')
        if not api_user:
            raise OdooApiError('ODOO_API_USER missing')
        return api_user.strip()

    def __validate_api_password(self, api_password: str | None) -> str:
        """
        Validate and return the API password.

        :param str api_password: API password to validate.
        :return: Validated password.
        :rtype: str
        :raises OdooApiError: If the password is invalid or missing.
        """
        api_password = api_password or getenv('ODOO_API_PASSWORD')
        if not api_password:
            raise OdooApiError('ODOO_API_PASSWORD missing')
        return api_password.strip()

    def __get_api_uid(self) -> int:
        """
        Get the UID of the API user.

        :return: User UID.
        :rtype: int
        :raises OdooApiError: If getting the UID fails or if Odoo
            rejects the credentials.
        """
        try:
            common = xmlrpc.client.ServerProxy(
                f'{self.api_host}/xmlrpc/2/common'
            )
            api_uid: object = common.authenticate(
                self.api_database, self.api_user, self.api_password, {}
            )
        except xmlrpc.client.ProtocolError as e:
            raise OdooApiError(
                f'Error de protocolo al realizar la solicitud XML-RPC: {e!s}'
            ) from e
        except xmlrpc.client.Fault as e:
            raise OdooApiError(
                f'Error de protocolo al realizar la solicitud XML-RPC: {e!s}'
            ) from e
        # Odoo returns False when the user or the password is invalid.
        if not _is_int(api_uid):
            raise OdooApiError(
                'No fue posible autenticar en Odoo: revisar la base de '
                'datos, el usuario y la contraseña de la API.'
            )
        return api_uid

    def _execute_kw(
        self, model: str, method: str, *arguments: OdooParam
    ) -> OdooValue:
        """
        Execute a model method through XML-RPC.

        :param str model: Model name.
        :param str method: Model method to execute.
        :param arguments: ``execute_kw`` arguments after the method
            (the method's positional and keyword arguments).
        :return: Response from Odoo.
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
        Execute an action on the given API model.

        :param str model: Name of the model on which the action is
            executed.
        :param str action: Action to execute on the model.
        :param list domains: Domains to filter the data (optional).
        :param dict action_data: Additional data for the action
            (optional).
        :return: Result of the executed action.
        :rtype: OdooValue
        :raises OdooApiError: If the arguments are invalid, if the
            execution fails or if the response from Odoo is invalid.
        """
        if domains is None:
            domains = []
        if action_data is None:
            action_data = {}
        # Delay to avoid the 429 error.
        time.sleep(2)
        if action not in {'create', 'create_context'}:
            if len(domains) == 0:
                raise OdooApiError(
                    "El argumento 'domains' no debe ser una lista vacía."
                )
            if action == 'write' and not isinstance(action_data, Mapping):
                raise OdooApiError(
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
            raise OdooApiError(
                f'Error al ejecutar la petición al modelo {model}. '
                f'Código de error {e.faultCode}. Error '
                f'{e.faultString}',
                code=e.faultCode,
            ) from e
        except ValueError as e:
            raise OdooApiError(
                f'Error al ejecutar la petición al modelo {model}. '
                f'Error: {e!s}'
            ) from e
        except xmlrpc.client.ProtocolError as e:
            raise OdooApiError(
                f'Error de protocolo al realizar la solicitud XML-RPC: {e!s}'
            ) from e


class OdooApiError(Exception):

    """
    Custom exception for errors in the API client.

    :param str message: Error message.
    :param int code: Error code (optional).
    :param dict params: Additional error parameters (optional).
    """

    def __init__(
        self,
        message: str,
        code: int | None = None,
        params: Mapping[str, object] | None = None,
    ) -> None:
        """
        Initialize the exception.

        Set the message, code and additional parameters.
        """
        self.message = message
        self.code = code
        self.params = params
        super().__init__(message)

    def __str__(self) -> str:
        """
        Return a string representation of the error.

        Gives clear context about the problem that occurred. This
        representation includes the "[Odoo]" prefix, followed by the
        error code if present, and the error message.

        If an error code is given, the format is:
        "[Odoo] Error {code}: {message}"

        If no error code is given, the format is:
        "[Odoo] {message}"

        :return: A string that represents the error clearly and
            concisely.
        """
        if self.code is not None:
            return f'[Odoo] Error {self.code}: {self.message}'
        else:
            return f'[Odoo] {self.message}'


ApiException = OdooApiError
"""
Former name of :class:`OdooApiError`.

Kept for compatibility with code that uses it. It is the same class, so
``except ApiException`` also catches errors raised as
:class:`OdooApiError`.
"""


def _unexpected_response(model: str, action: str) -> OdooApiError:
    """
    Create the error for an Odoo response with an unexpected type.

    :param str model: Queried model.
    :param str action: Executed action.
    :return: Exception to raise.
    :rtype: OdooApiError
    """
    return OdooApiError(
        f"Odoo entregó una respuesta inesperada para '{action}' en el "
        f'modelo {model}.'
    )


def _as_records(value: OdooValue, model: str, action: str) -> list[OdooRecord]:
    """
    Validate that the Odoo response is a list of records.

    :param OdooValue value: Response from Odoo.
    :param str model: Queried model.
    :param str action: Executed action.
    :return: Records returned by Odoo.
    :rtype: list[OdooRecord]
    :raises OdooApiError: If the response is not a list of records.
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
    Validate that the Odoo response is a list of IDs.

    :param OdooValue value: Response from Odoo.
    :param str model: Queried model.
    :param str action: Executed action.
    :return: IDs returned by Odoo.
    :rtype: list[int]
    :raises OdooApiError: If the response is not a list of IDs.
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
    Validate that the Odoo response is an integer.

    :param OdooValue value: Response from Odoo.
    :param str model: Queried model.
    :param str action: Executed action.
    :return: Integer returned by Odoo.
    :rtype: int
    :raises OdooApiError: If the response is not an integer.
    """
    if not _is_int(value):
        raise _unexpected_response(model, action)
    return value


def _as_bool(value: OdooValue, model: str, action: str) -> bool:
    """
    Validate that the Odoo response is a boolean.

    :param OdooValue value: Response from Odoo.
    :param str model: Queried model.
    :param str action: Executed action.
    :return: Boolean returned by Odoo.
    :rtype: bool
    :raises OdooApiError: If the response is not a boolean.
    """
    if not isinstance(value, bool):
        raise _unexpected_response(model, action)
    return value


class ApiBase:

    """
    Base class for the classes that consume the API (wrappers).

    :param str api_host: API host.
    :param str api_database: API database.
    :param str api_user: API user.
    :param str api_password: API password.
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
        Initialize the API base.

        Set up the connection and authentication details.
        """
        self.client = ApiClient(api_host, api_database, api_user, api_password)

    def search(
        self, domains: OdooDomain, action_data: OdooKwargs | None = None
    ) -> list[int]:
        """
        Perform a search on the given API model.

        :param list domains: Domains to filter the data.
        :param dict action_data: Additional data for the action
            (optional).
        :return: IDs of the records found.
        :rtype: list[int]
        """
        if action_data is None:
            action_data = {}
        if not self.model:
            raise OdooApiError('El modelo no está definido')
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
        Perform a search and return the records read.

        :param list domains: Domains to filter the data.
        :param dict action_data: Additional data for the action
            (optional).
        :return: Records read.
        :rtype: list[OdooRecord]
        """
        if action_data is None:
            action_data = {}
        if not self.model:
            raise OdooApiError('El modelo no está definido')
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
        Count the records that match the given domains.

        :param list domains: Domains to filter the data.
        :param dict action_data: Additional data for the action
            (optional).
        :return: Number of records found.
        :rtype: int
        """
        if action_data is None:
            action_data = {}
        if not self.model:
            raise OdooApiError('El modelo no está definido')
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
        Read the given records of the model.

        :param list domains: IDs of the records to read.
        :param dict action_data: Additional data for the action
            (optional).
        :return: Records read.
        :rtype: list[OdooRecord]
        """
        if action_data is None:
            action_data = {}
        if not self.model:
            raise OdooApiError('El modelo no está definido')
        return _as_records(
            self.client.client_execute_kw(
                self.model, 'read', domains=domains, action_data=action_data
            ),
            self.model,
            'read',
        )

    def create(self, action_data: OdooDomain) -> int:
        """
        Create a new record in the model.

        :param list action_data: ``create`` arguments: a list with the
            data dictionary of the new record.
        :return: ID of the created record.
        :rtype: int
        """
        if not self.model:
            raise OdooApiError('El modelo no está definido')
        return _as_int(
            self.client.client_execute_kw(
                self.model, 'create', action_data=action_data
            ),
            self.model,
            'create',
        )

    def write(self, domains: OdooDomain, action_data: OdooKwargs) -> bool:
        """
        Update the given records of the model.

        :param list domains: Domains to identify the records to
            update.
        :param dict action_data: Data to update in the records.
        :return: True if the update succeeded, False otherwise.
        :rtype: bool
        """
        if not self.model:
            raise OdooApiError('El modelo no está definido')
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
        Delete the given records of the model.

        :param list domains: Domains to identify the records to
            delete.
        :param dict action_data: Additional data for the action
            (optional).
        :return: True if the deletion succeeded, False otherwise.
        :rtype: bool
        """
        if action_data is None:
            action_data = {}
        if not self.model:
            raise OdooApiError('El modelo no está definido')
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
        Execute a custom action on the given model.

        :param str action: Action to execute on the model.
        :param list domains: Domains to filter the data.
        :param dict action_data: Additional data for the action
            (optional).
        :return: Result of the executed action.
        :rtype: OdooValue
        """
        if action_data is None:
            action_data = {}
        if not self.model:
            raise OdooApiError('El modelo no está definido')
        return self.client.client_execute_kw(
            self.model, action, domains=domains, action_data=action_data
        )
