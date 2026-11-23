#
# Odoo: Cliente de API en Python - Pruebas.
# Copyright (C) Dinn Odoo <https://www.dinnodoo.com>
#

"""Pruebas de ApiClient, ApiException y las funciones de campos."""

import xmlrpc.client

import pytest

from odoo_api_client import (
    ApiClient,
    ApiException,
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
    """Al crearse, autentica en ``common`` y usa ``object`` después."""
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
    """Sin argumentos, usa las variables de entorno sin espacios."""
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
    """Si falta una credencial, lo indica sin intentar autenticar."""
    values = {
        'ODOO_API_HOST': HOST,
        'ODOO_API_DATABASE': DATABASE,
        'ODOO_API_USER': USER,
        'ODOO_API_PASSWORD': PASSWORD,
    }
    for variable, value in values.items():
        if variable != missing:
            monkeypatch.setenv(variable, value)

    with pytest.raises(ApiException, match=f'{missing} missing'):
        ApiClient()
    assert odoo.auth_calls == []


def test_init_with_rejected_credentials_raises(odoo: FakeOdoo) -> None:
    """Odoo entrega False con credenciales inválidas: es un error."""
    odoo.uid = False

    with pytest.raises(ApiException, match='No fue posible autenticar'):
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
    """Los errores de XML-RPC al autenticar se informan como ApiException."""
    odoo.auth_error = error

    with pytest.raises(ApiException, match='Error de protocolo') as info:
        ApiClient(**CREDENTIALS)
    assert info.value.__cause__ is error


def test_create_sends_action_data_as_arguments(
    odoo: FakeOdoo, sleeps: list[float]
) -> None:
    """``create`` envía action_data como argumentos posicionales."""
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
    """``create_context`` crea con domains y action_data como contexto."""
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
    """``write`` envía los IDs y los valores como argumentos."""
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
    """Otras acciones envían el dominio y action_data con nombre."""
    odoo.respond(MODEL, 'search_read', [{'id': PARTNER_ID}])
    client = ApiClient(**CREDENTIALS)

    # Las tuplas se envían como listas de XML-RPC.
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
    """Un dominio vacío no se envía: afectaría a todos los registros."""
    client = ApiClient(**CREDENTIALS)

    with pytest.raises(ApiException, match="'domains' no debe ser"):
        client.client_execute_kw(MODEL, action, domains=[])
    assert odoo.calls == []


def test_write_without_dict_raises_without_request(odoo: FakeOdoo) -> None:
    """``write`` exige un diccionario con los valores a escribir."""
    client = ApiClient(**CREDENTIALS)

    with pytest.raises(ApiException, match="'write', 'action_data' debe"):
        client.client_execute_kw(
            MODEL, 'write', domains=[PARTNER_ID], action_data=['Nuevo']
        )
    assert odoo.calls == []


def test_fault_raises_api_exception_with_code(odoo: FakeOdoo) -> None:
    """Un error de Odoo se informa con su código y mensaje."""
    odoo.respond(MODEL, 'read', xmlrpc.client.Fault(FAULT_CODE, 'Sin acceso'))
    client = ApiClient(**CREDENTIALS)

    with pytest.raises(ApiException) as info:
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
def test_request_errors_raise_api_exception(
    odoo: FakeOdoo, error: Exception, message: str
) -> None:
    """Los errores de la solicitud se informan como ApiException."""
    odoo.respond(MODEL, 'read', error)
    client = ApiClient(**CREDENTIALS)

    with pytest.raises(ApiException, match=message) as info:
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
    """Una respuesta que Odoo no entrega por XML-RPC es un error."""
    odoo.respond_raw(MODEL, 'read', response)
    client = ApiClient(**CREDENTIALS)

    with pytest.raises(ApiException, match=message):
        client.client_execute_kw(MODEL, 'read', domains=[PARTNER_ID])


def test_api_exception_str_without_code() -> None:
    """Sin código, el error solo tiene el prefijo y el mensaje."""
    error = ApiException('Mensaje', params={'campo': 'valor'})

    assert str(error) == '[Odoo] Mensaje'
    assert error.params == {'campo': 'valor'}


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
    """Un many2one se lee como [id, nombre], o vacío como False."""
    assert many2one_id(value) == expected_id
    assert many2one_name(value) == expected_name


@pytest.mark.parametrize('record', [{}, {'id': False}, {'id': '5'}])
def test_record_id_without_valid_id_raises(record: OdooRecord) -> None:
    """Un registro sin ID entero es un error, no un ID inventado."""
    with pytest.raises(ApiException, match='no tiene un ID válido'):
        record_id(record)


def test_record_id() -> None:
    """El ID del registro se entrega como entero."""
    assert record_id({'id': PARTNER_ID, 'name': 'Cliente'}) == PARTNER_ID
