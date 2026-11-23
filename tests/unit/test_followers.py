#
# Odoo: Cliente de API en Python - Pruebas.
# Copyright (C) Dinn Odoo <https://www.dinnodoo.com>
#

"""Pruebas de MailFollowers."""

from odoo_api_client import OdooRecord
from odoo_api_client.models.mail.followers import MailFollowers
from tests.unit.fake_odoo import CREDENTIALS, FakeOdoo

RES_MODEL = 'helpdesk.ticket'
RES_ID = 100
FOLLOWER_ID = 200
PARTNER_ID = 300
OTHER_PARTNER_ID = 301
USER_ID = 400
MISSING_USER_ID = 401
USER_WITHOUT_PARTNER_ID = 402


def test_remove_follower_from_record_unlinks_follower(odoo: FakeOdoo) -> None:
    """Si el partner sigue el registro, se elimina el seguidor."""
    odoo.respond('mail.followers', 'search', [FOLLOWER_ID])
    odoo.respond('mail.followers', 'unlink', True)

    removed = MailFollowers(**CREDENTIALS).remove_follower_from_record(
        RES_MODEL, RES_ID, PARTNER_ID
    )

    assert removed is True
    [search] = odoo.calls_to('mail.followers', 'search')
    assert search.args == [
        [
            ['res_model', '=', RES_MODEL],
            ['res_id', '=', RES_ID],
            ['partner_id', '=', PARTNER_ID],
        ]
    ]
    [unlink] = odoo.calls_to('mail.followers', 'unlink')
    assert unlink.args == [[FOLLOWER_ID]]


def test_remove_follower_from_record_without_follower(odoo: FakeOdoo) -> None:
    """Si el partner no sigue el registro, no se elimina nada."""
    odoo.respond('mail.followers', 'search', [])

    removed = MailFollowers(**CREDENTIALS).remove_follower_from_record(
        RES_MODEL, RES_ID, PARTNER_ID
    )

    assert removed is False
    assert odoo.calls_to('mail.followers', 'unlink') == []


def test_add_follower_to_record(odoo: FakeOdoo) -> None:
    """Crea el seguidor y entrega el registro creado."""
    odoo.respond('mail.followers', 'create', FOLLOWER_ID)
    odoo.respond('mail.followers', 'read', [{'id': FOLLOWER_ID}])

    follower = MailFollowers(**CREDENTIALS).add_follower_to_record(
        RES_MODEL, RES_ID, PARTNER_ID
    )

    assert follower == [{'id': FOLLOWER_ID}]
    [create] = odoo.calls_to('mail.followers', 'create')
    assert create.args == [
        {'res_model': RES_MODEL, 'res_id': RES_ID, 'partner_id': PARTNER_ID}
    ]


def test_remove_follower_by_user_id_skips_users_not_found(
    odoo: FakeOdoo,
) -> None:
    """Los usuarios inexistentes o sin partner se omiten, sin error."""
    user: OdooRecord = {
        'id': USER_ID,
        'name': 'Usuario',
        'partner_id': [PARTNER_ID, 'U'],
    }
    odoo.respond(
        'res.users',
        'read',
        [user],
        [],
        [{'id': USER_WITHOUT_PARTNER_ID, 'partner_id': False}],
    )
    odoo.respond('mail.followers', 'search', [FOLLOWER_ID])
    odoo.respond('mail.followers', 'unlink', True)

    removed = MailFollowers(**CREDENTIALS).remove_follower_by_user_id(
        RES_MODEL, RES_ID, [USER_ID, MISSING_USER_ID, USER_WITHOUT_PARTNER_ID]
    )

    assert removed == [user]
    [search] = odoo.calls_to('mail.followers', 'search')
    assert search.args == [
        [
            ['res_model', '=', RES_MODEL],
            ['res_id', '=', RES_ID],
            ['partner_id', '=', PARTNER_ID],
        ]
    ]


def test_remove_follower_by_user_id_without_follower(odoo: FakeOdoo) -> None:
    """Un usuario que no sigue el registro no se informa como removido."""
    odoo.respond(
        'res.users', 'read', [{'id': USER_ID, 'partner_id': [PARTNER_ID]}]
    )
    odoo.respond('mail.followers', 'search', [])

    removed = MailFollowers(**CREDENTIALS).remove_follower_by_user_id(
        RES_MODEL, RES_ID, [USER_ID]
    )

    assert removed == []


def test_remove_follower_by_partner_id(odoo: FakeOdoo) -> None:
    """Entrega solo los partners que eran seguidores y existen."""
    partner: OdooRecord = {'id': PARTNER_ID, 'name': 'Cliente'}
    odoo.respond(
        'res.partner',
        'read',
        [partner],
        [{'id': OTHER_PARTNER_ID, 'name': 'Otro'}],
        [],
    )
    odoo.respond('mail.followers', 'search', [FOLLOWER_ID], [])
    odoo.respond('mail.followers', 'unlink', True)

    removed = MailFollowers(**CREDENTIALS).remove_follower_by_partner_id(
        RES_MODEL, RES_ID, [PARTNER_ID, OTHER_PARTNER_ID, 999]
    )

    assert removed == [partner]
