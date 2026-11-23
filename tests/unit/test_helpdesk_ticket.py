#
# Odoo: Cliente de API en Python - Pruebas.
# Copyright (C) Dinn Odoo <https://www.dinnodoo.com>
#

"""Pruebas de HelpdeskTicket.create_ticket."""

import base64

import pytest

from odoo_api_client import ApiException
from odoo_api_client.models.helpdesk.helpdesk_ticket import HelpdeskTicket
from tests.unit.fake_odoo import CREDENTIALS, FakeOdoo

PARTNER_ID = 1
TEAM_ID = 2
TICKET_ID = 3
TOPIC = 4
TAG_ID = 5
ATTACHMENT_ID = 6
EMAIL = 'Cliente@Example.com'


def test_create_ticket_with_existing_partner_and_attachment(
    odoo: FakeOdoo,
) -> None:
    """Usa el partner existente, la etiqueta del tema y crea el adjunto."""
    content = base64.b64encode(b'contenido')
    odoo.respond('res.partner', 'search', [PARTNER_ID])
    odoo.respond('helpdesk.team', 'search', [TEAM_ID])
    odoo.respond('helpdesk.ticket', 'create', TICKET_ID)
    odoo.respond('ir.attachment', 'create', ATTACHMENT_ID)
    odoo.respond('helpdesk.ticket', 'read', [{'id': TICKET_ID}])

    ticket = HelpdeskTicket(**CREDENTIALS).create_ticket(
        'Cliente',
        EMAIL,
        TOPIC,
        'Asunto',
        'Mensaje',
        TEAM_ID,
        attachments=[{'file_name': 'a.txt', 'file_content': content}],
        extra_data={'priority': '3'},
    )

    assert ticket == {'id': TICKET_ID}
    [partner_search] = odoo.calls_to('res.partner', 'search')
    assert partner_search.args == [[['email', '=', EMAIL.lower()]]]
    [create] = odoo.calls_to('helpdesk.ticket', 'create')
    assert create.args == [
        {
            'name': 'Asunto',
            'description': 'Mensaje',
            'team_id': TEAM_ID,
            'partner_id': PARTNER_ID,
            'priority': '3',
            'tag_ids': [TOPIC],
        }
    ]
    [attachment] = odoo.calls_to('ir.attachment', 'create')
    assert attachment.args == [
        {
            'name': 'a.txt',
            'type': 'binary',
            'datas': content.decode(),
            'res_model': 'helpdesk.ticket',
            'res_id': TICKET_ID,
        }
    ]


def test_create_ticket_creates_partner_and_keeps_extra_tags(
    odoo: FakeOdoo,
) -> None:
    """Crea el partner si no existe y respeta las etiquetas indicadas."""
    odoo.respond('res.partner', 'search', [])
    odoo.respond('res.partner', 'create', PARTNER_ID)
    odoo.respond('helpdesk.team', 'search', [TEAM_ID])
    odoo.respond('helpdesk.ticket', 'create', TICKET_ID)
    odoo.respond('helpdesk.ticket', 'read', [{'id': TICKET_ID}])

    HelpdeskTicket(**CREDENTIALS).create_ticket(
        'Cliente',
        EMAIL,
        TOPIC,
        'Asunto',
        'Mensaje',
        TEAM_ID,
        extra_data={'tag_ids': [TAG_ID]},
    )

    [partner_create] = odoo.calls_to('res.partner', 'create')
    assert partner_create.args == [
        {
            'name': 'Cliente',
            'type': 'contact',
            'company_type': 'person',
            'email': EMAIL.lower(),
        }
    ]
    [create] = odoo.calls_to('helpdesk.ticket', 'create')
    assert create.args == [
        {
            'name': 'Asunto',
            'description': 'Mensaje',
            'team_id': TEAM_ID,
            'partner_id': PARTNER_ID,
            'tag_ids': [TAG_ID],
        }
    ]


def test_create_ticket_with_team_not_found_raises(odoo: FakeOdoo) -> None:
    """Sin el equipo no se crea el ticket."""
    odoo.respond('res.partner', 'search', [PARTNER_ID])
    odoo.respond('helpdesk.team', 'search', [])

    with pytest.raises(ApiException, match=f'equipo del ID {TEAM_ID}'):
        HelpdeskTicket(**CREDENTIALS).create_ticket(
            'Cliente', EMAIL, TOPIC, 'Asunto', 'Mensaje', TEAM_ID
        )
    assert odoo.calls_to('helpdesk.ticket', 'create') == []


def test_create_ticket_not_read_raises(odoo: FakeOdoo) -> None:
    """Si el ticket creado no se puede leer, es un error."""
    odoo.respond('res.partner', 'search', [PARTNER_ID])
    odoo.respond('helpdesk.team', 'search', [TEAM_ID])
    odoo.respond('helpdesk.ticket', 'create', TICKET_ID)
    odoo.respond('helpdesk.ticket', 'read', [])

    with pytest.raises(ApiException, match=f'creado con ID {TICKET_ID}'):
        HelpdeskTicket(**CREDENTIALS).create_ticket(
            'Cliente', EMAIL, TOPIC, 'Asunto', 'Mensaje', TEAM_ID
        )
