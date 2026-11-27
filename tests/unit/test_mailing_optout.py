"""Tests for MailingSubscriptionOptout."""

from odoo_api_client import OdooValue
from odoo_api_client.models.mailing.optout import MailingSubscriptionOptout
from tests.unit.fake_odoo import CREDENTIALS, FakeOdoo

MODEL = 'mailing.subscription.optout'
REASONS: list[OdooValue] = [
    {'id': 1, 'name': 'Ya no me interesa'},
    {'id': 2, 'name': 'Otro'},
]


def test_get_all_reasons_in_configured_order(odoo: FakeOdoo) -> None:
    """All reasons are returned in the order configured in Odoo."""
    odoo.respond(MODEL, 'search_read', REASONS)

    reasons = MailingSubscriptionOptout(**CREDENTIALS).get_all_reasons()

    assert reasons == REASONS
    [call] = odoo.calls
    assert call.args == [[['id', '>', 0]]]
    assert call.kwargs == {'fields': ['id', 'name'], 'order': 'sequence, id'}


def test_find_by_name_searches_partial_name(odoo: FakeOdoo) -> None:
    """The search matches a partial name, case-insensitively."""
    odoo.respond(MODEL, 'search_read', REASONS[1:])

    reasons = MailingSubscriptionOptout(**CREDENTIALS).find_by_name('otr')

    assert reasons == REASONS[1:]
    [call] = odoo.calls
    assert call.args == [[['name', 'ilike', 'otr']]]
    assert call.kwargs == {'fields': ['id', 'name']}
