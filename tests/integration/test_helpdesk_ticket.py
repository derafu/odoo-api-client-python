#
# Odoo: Cliente de API en Python - Pruebas.
# Copyright (C) Dinn Odoo <https://www.dinnodoo.com>
#

"""Pruebas de integración del modelo de tickets de soporte."""

import base64
from os import getenv

import pytest

from odoo_api_client.models.helpdesk.helpdesk_ticket import HelpdeskTicket
from tests.integration.environment import required_env

pytestmark = pytest.mark.integration

# Etiqueta del ticket: soporte con la plataforma.
TOPIC = 1
LIST_LIMIT = 2


@pytest.fixture(scope='module')
def client() -> HelpdeskTicket:
    """
    Cliente de tickets de soporte con las credenciales del entorno.

    :return: Cliente de HelpdeskTicket.
    :rtype: HelpdeskTicket
    """
    return HelpdeskTicket()


def test_create_helpdesk_ticket(
    client: HelpdeskTicket, *, verbose: bool
) -> None:
    """Crea un ticket de prueba con un adjunto (crea datos en Odoo)."""
    partner_email = required_env('TEST_ODOO_HELPDESK_TICKET_PARTNER_EMAIL')
    team_id = int(required_env('TEST_ODOO_HELPDESK_TICKET_TEAM_ID'))
    contenido_archivo = 'Este es un ejemplo de texto para el archivo adjunto.'

    ticket = client.create_ticket(
        '[TEST] - Nicolás',
        partner_email,
        TOPIC,
        '[TEST] - Error en el archivo',
        '[TEST] - Hay un error en el API Client',
        team_id,
        attachments=[
            {
                'file_name': 'archivo_test.txt',
                'file_content': base64.b64encode(contenido_archivo.encode()),
            }
        ],
        extra_data={'tag_ids': [1], 'priority': '3'},
    )

    assert isinstance(ticket['id'], int)
    if verbose:
        print(f'test_create_helpdesk_ticket() ID del Ticket: {ticket["id"]}')
        print('Ticket Creado ', ticket)


def test_list_helpdesk_ticket(
    client: HelpdeskTicket, *, verbose: bool
) -> None:
    """Lista tickets del correo de prueba."""
    partner_email = getenv(
        'TEST_ODOO_HELPDESK_TICKET_PARTNER_EMAIL', ''
    ).strip()

    helpdesk_ticket = client.search_read(
        [['partner_email', '=', partner_email]],
        action_data={'limit': LIST_LIMIT},
    )

    assert len(helpdesk_ticket) <= LIST_LIMIT
    if verbose:
        print('test_list_helpdesk_ticket(): Información ', helpdesk_ticket)
