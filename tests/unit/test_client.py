"""Tests for ApiClient, OdooApiError and the field functions."""

import xmlrpc.client

import pytest

from odoo_api_client import (
    ApiClient,
    ApiException,
    OdooApiError,
    OdooRecord,
    OdooValue,
    many2one_id,
    many2one_name,
    record_id,
)
from tests.unit.fake_odoo import (
    CREDENTIALS,
    DATABASE,
    HOST,
    PASSWORD,
    UID,
    USER,
    FakeOdoo,
)

MODEL = 'res.partner'
FAULT_CODE = 2
PARTNER_ID = 5


def test_init_authenticates_and_connects_to_object_endpoint(
    odoo: FakeOdoo,
) -> None:
    """On creation, it authenticates on ``common``, then uses ``object``."""
    client = ApiClient(**CREDENTIALS)

    assert client.api_uid == UID
    assert odoo.auth_calls == [(DATABASE, USER, PASSWORD, {})]
    assert odoo.urls == [
        f'{HOST}/xmlrpc/2/common',
        f'{HOST}/xmlrpc/2/object',
    ]


def test_init_reads_credentials_from_environment(
    odoo: FakeOdoo, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Without arguments, the environment variables are used, stripped."""
    monkeypatch.setenv('ODOO_API_HOST', f' {HOST} ')
    monkeypatch.setenv('ODOO_API_DATABASE', f' {DATABASE} ')
    monkeypatch.setenv('ODOO_API_USER', f' {USER} ')
    monkeypatch.setenv('ODOO_API_PASSWORD', f' {PASSWORD} ')

    client = ApiClient()

    assert (
        client.api_host,
        client.api_database,
        client.api_user,
        client.api_password,
    ) == (HOST, DATABASE, USER, PASSWORD)
    assert odoo.auth_calls == [(DATABASE, USER, PASSWORD, {})]


@pytest.mark.parametrize(
    'missing',
    [
        'ODOO_API_HOST',
        'ODOO_API_DATABASE',
        'ODOO_API_USER',
        'ODOO_API_PASSWORD',
    ],
)
def test_init_without_credential_raises(
    odoo: FakeOdoo, monkeypatch: pytest.MonkeyPatch, missing: str
) -> None:
    """A missing credential is reported without trying to authenticate."""
    values = {
        'ODOO_API_HOST': HOST,
        'ODOO_API_DATABASE': DATABASE,
        'ODOO_API_USER': USER,
        'ODOO_API_PASSWORD': PASSWORD,
    }
    for variable, value in values.items():
        if variable != missing:
            monkeypatch.setenv(variable, value)

    with pytest.raises(OdooApiError, match=f'{missing} missing'):
        ApiClient()
    assert odoo.auth_calls == []


def test_init_with_rejected_credentials_raises(odoo: FakeOdoo) -> None:
    """Odoo returns False for invalid credentials: it is an error."""
    odoo.uid = False

    with pytest.raises(OdooApiError, match='No fue posible autenticar'):
        ApiClient(**CREDENTIALS)


@pytest.mark.parametrize(
    'error',
    [
        xmlrpc.client.Fault(1, 'Access Denied'),
        xmlrpc.client.ProtocolError(HOST, 502, 'Bad Gateway', {}),
    ],
)
def test_init_with_xmlrpc_error_raises(
    odoo: FakeOdoo, error: Exception
) -> None:
    """XML-RPC errors on authentication are reported as OdooApiError."""
    odoo.auth_error = error

    with pytest.raises(OdooApiError, match='Error de protocolo') as info:
        ApiClient(**CREDENTIALS)
    assert info.value.__cause__ is error


def test_create_sends_action_data_as_arguments(
    odoo: FakeOdoo, sleeps: list[float]
) -> None:
    """``create`` sends action_data as positional arguments."""
    odoo.respond(MODEL, 'create', PARTNER_ID)
    client = ApiClient(**CREDENTIALS)

    result = client.client_execute_kw(
        MODEL, 'create', action_data=[{'name': 'Cliente'}]
    )

    assert result == PARTNER_ID
    [call] = odoo.calls
    assert call.credentials == (DATABASE, UID, PASSWORD)
    assert (call.model, call.method) == (MODEL, 'create')
    assert call.args == [{'name': 'Cliente'}]
    assert call.kwargs is None
    assert sleeps == [2]


def test_create_context_sends_domains_and_action_data_as_kwargs(
    odoo: FakeOdoo,
) -> None:
    """``create_context`` creates with domains and action_data as context."""
    odoo.respond(MODEL, 'create', PARTNER_ID)
    client = ApiClient(**CREDENTIALS)

    client.client_execute_kw(
        MODEL,
        'create_context',
        domains=[{'name': 'Cliente'}],
        action_data={'context': {'lang': 'es_CL'}},
    )

    [call] = odoo.calls
    assert call.method == 'create'
    assert call.args == [{'name': 'Cliente'}]
    assert call.kwargs == {'context': {'lang': 'es_CL'}}


def test_write_sends_domains_and_values_as_arguments(odoo: FakeOdoo) -> None:
    """``write`` sends the IDs and the values as arguments."""
    odoo.respond(MODEL, 'write', True)
    client = ApiClient(**CREDENTIALS)

    result = client.client_execute_kw(
        MODEL, 'write', domains=[PARTNER_ID], action_data={'name': 'Nuevo'}
    )

    assert result is True
    [call] = odoo.calls
    assert call.args == [[PARTNER_ID], {'name': 'Nuevo'}]
    assert call.kwargs is None


def test_other_actions_send_domains_and_action_data_as_kwargs(
    odoo: FakeOdoo,
) -> None:
    """Other actions send the domain and action_data as keyword args."""
    odoo.respond(MODEL, 'search_read', [{'id': PARTNER_ID}])
    client = ApiClient(**CREDENTIALS)

    # Tuples are sent as XML-RPC lists.
    result = client.client_execute_kw(
        MODEL,
        'search_read',
        domains=(('email', '=', USER),),
        action_data={'fields': ('id',)},
    )

    assert result == [{'id': PARTNER_ID}]
    [call] = odoo.calls
    assert call.args == [[['email', '=', USER]]]
    assert call.kwargs == {'fields': ['id']}


@pytest.mark.parametrize('action', ['search', 'read', 'write', 'unlink'])
def test_empty_domains_raises_without_request(
    odoo: FakeOdoo, action: str
) -> None:
    """An empty domain is not sent: it would affect every record."""
    client = ApiClient(**CREDENTIALS)

    with pytest.raises(OdooApiError, match="'domains' no debe ser"):
        client.client_execute_kw(MODEL, action, domains=[])
    assert odoo.calls == []


def test_write_without_dict_raises_without_request(odoo: FakeOdoo) -> None:
    """``write`` requires a dictionary with the values to write."""
    client = ApiClient(**CREDENTIALS)

    with pytest.raises(OdooApiError, match="'write', 'action_data' debe"):
        client.client_execute_kw(
            MODEL, 'write', domains=[PARTNER_ID], action_data=['Nuevo']
        )
    assert odoo.calls == []


def test_fault_raises_odoo_api_error_with_code(odoo: FakeOdoo) -> None:
    """A fault from Odoo is reported with its code and message."""
    odoo.respond(MODEL, 'read', xmlrpc.client.Fault(FAULT_CODE, 'Sin acceso'))
    client = ApiClient(**CREDENTIALS)

    with pytest.raises(OdooApiError) as info:
        client.client_execute_kw(MODEL, 'read', domains=[PARTNER_ID])

    assert info.value.code == FAULT_CODE
    assert 'Sin acceso' in info.value.message
    assert str(info.value).startswith(f'[Odoo] Error {FAULT_CODE}: ')


@pytest.mark.parametrize(
    ('error', 'message'),
    [
        (ValueError('respuesta inválida'), 'respuesta inválida'),
        (
            xmlrpc.client.ProtocolError(HOST, 429, 'Too Many Requests', {}),
            'Error de protocolo',
        ),
    ],
)
def test_request_errors_raise_odoo_api_error(
    odoo: FakeOdoo, error: Exception, message: str
) -> None:
    """Request errors are reported as OdooApiError."""
    odoo.respond(MODEL, 'read', error)
    client = ApiClient(**CREDENTIALS)

    with pytest.raises(OdooApiError, match=message) as info:
        client.client_execute_kw(MODEL, 'read', domains=[PARTNER_ID])
    assert info.value.__cause__ is error


@pytest.mark.parametrize(
    ('response', 'message'),
    [
        ([{'datas': b'binario'}], 'tipo no soportado: bytes'),
        ({1: 'campo'}, 'campo que no es texto'),
    ],
)
def test_response_not_from_odoo_raises(
    odoo: FakeOdoo, response: object, message: str
) -> None:
    """A response that Odoo does not return over XML-RPC is an error."""
    odoo.respond_raw(MODEL, 'read', response)
    client = ApiClient(**CREDENTIALS)

    with pytest.raises(OdooApiError, match=message):
        client.client_execute_kw(MODEL, 'read', domains=[PARTNER_ID])


def test_odoo_api_error_str_without_code() -> None:
    """Without a code, the error has only the prefix and the message."""
    error = OdooApiError('Mensaje', params={'campo': 'valor'})

    assert str(error) == '[Odoo] Mensaje'
    assert error.params == {'campo': 'valor'}


def test_api_exception_name_still_catches_errors(odoo: FakeOdoo) -> None:
    """The former name ``ApiException`` still catches the errors."""
    odoo.respond(MODEL, 'read', xmlrpc.client.Fault(FAULT_CODE, 'Sin acceso'))
    client = ApiClient(**CREDENTIALS)

    with pytest.raises(ApiException) as info:
        client.client_execute_kw(MODEL, 'read', domains=[PARTNER_ID])

    assert type(info.value) is OdooApiError
    assert info.value.code == FAULT_CODE


@pytest.mark.parametrize(
    ('value', 'expected_id', 'expected_name'),
    [
        ([PARTNER_ID, 'Cliente'], PARTNER_ID, 'Cliente'),
        (False, None, None),
        ([], None, None),
        ([PARTNER_ID], PARTNER_ID, None),
        ([PARTNER_ID, False], PARTNER_ID, None),
    ],
)
def test_many2one(
    value: OdooValue, expected_id: int | None, expected_name: str | None
) -> None:
    """A many2one is read as [id, name], or as False when empty."""
    assert many2one_id(value) == expected_id
    assert many2one_name(value) == expected_name


@pytest.mark.parametrize('record', [{}, {'id': False}, {'id': '5'}])
def test_record_id_without_valid_id_raises(record: OdooRecord) -> None:
    """A record without an integer ID is an error, not a made-up ID."""
    with pytest.raises(OdooApiError, match='no tiene un ID válido'):
        record_id(record)


def test_record_id() -> None:
    """The record ID is returned as an integer."""
    assert record_id({'id': PARTNER_ID, 'name': 'Cliente'}) == PARTNER_ID
