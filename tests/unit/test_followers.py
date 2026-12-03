"""Tests for MailFollowers."""

from odoo_api_client import OdooRecord
from odoo_api_client.models.mail.followers import MailFollowers
from tests.unit.fake_odoo import CREDENTIALS, ODOO_SUCCESS, FakeOdoo

RES_MODEL = 'helpdesk.ticket'
RES_ID = 100
FOLLOWER_ID = 200
PARTNER_ID = 300
OTHER_PARTNER_ID = 301
USER_ID = 400
MISSING_USER_ID = 401
USER_WITHOUT_PARTNER_ID = 402


def test_remove_follower_from_record_unlinks_follower(odoo: FakeOdoo) -> None:
    """If the partner follows the record, the follower is removed."""
    odoo.respond('mail.followers', 'search', [FOLLOWER_ID])
    odoo.respond('mail.followers', 'unlink', ODOO_SUCCESS)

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
    """If the partner does not follow the record, nothing is removed."""
    odoo.respond('mail.followers', 'search', [])

    removed = MailFollowers(**CREDENTIALS).remove_follower_from_record(
        RES_MODEL, RES_ID, PARTNER_ID
    )

    assert removed is False
    assert odoo.calls_to('mail.followers', 'unlink') == []


def test_add_follower_to_record(odoo: FakeOdoo) -> None:
    """The follower is created and the created record is returned."""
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
    """Missing users and users without a partner are skipped silently."""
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
    odoo.respond('mail.followers', 'unlink', ODOO_SUCCESS)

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
    """A user who does not follow the record is not reported as removed."""
    odoo.respond(
        'res.users', 'read', [{'id': USER_ID, 'partner_id': [PARTNER_ID]}]
    )
    odoo.respond('mail.followers', 'search', [])

    removed = MailFollowers(**CREDENTIALS).remove_follower_by_user_id(
        RES_MODEL, RES_ID, [USER_ID]
    )

    assert removed == []


def test_remove_follower_by_partner_id(odoo: FakeOdoo) -> None:
    """Only the partners that exist and were followers are returned."""
    partner: OdooRecord = {'id': PARTNER_ID, 'name': 'Cliente'}
    odoo.respond(
        'res.partner',
        'read',
        [partner],
        [{'id': OTHER_PARTNER_ID, 'name': 'Otro'}],
        [],
    )
    odoo.respond('mail.followers', 'search', [FOLLOWER_ID], [])
    odoo.respond('mail.followers', 'unlink', ODOO_SUCCESS)

    removed = MailFollowers(**CREDENTIALS).remove_follower_by_partner_id(
        RES_MODEL, RES_ID, [PARTNER_ID, OTHER_PARTNER_ID, 999]
    )

    assert removed == [partner]
