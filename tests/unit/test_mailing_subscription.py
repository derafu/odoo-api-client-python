"""Tests for MailingSubscription."""

import inspect
from collections.abc import Callable

import pytest

from odoo_api_client import OdooApiError, OdooValue
from odoo_api_client.models.mailing.subscription import MailingSubscription
from tests.unit.fake_odoo import CREDENTIALS, ODOO_SUCCESS, FakeOdoo

MODEL = 'mailing.subscription'
CONTACT = 'mailing.contact'
OPTOUT = 'mailing.subscription.optout'
EMAIL = 'contacto@example.com'
LIST_ID = 10
OTHER_LIST_ID = 11
CONTACT_ID = 20
MISSING_CONTACT_ID = 21
SUBSCRIPTION_ID = 30
OTHER_SUBSCRIPTION_ID = 31


@pytest.mark.parametrize(
    ('method', 'flag'),
    [
        (MailingSubscription.remove_from_mailing, 'opt_out'),
        (MailingSubscription.get_emails_from_list, 'include_opted_out'),
        (MailingSubscription.get_subscriptions_by_email, 'include_opted_out'),
    ],
)
def test_boolean_options_are_keyword_only(
    method: Callable[..., object], flag: str
) -> None:
    """The boolean options can only be passed by name."""
    parameter = inspect.signature(method).parameters[flag]
    assert parameter.kind is inspect.Parameter.KEYWORD_ONLY
REASON_ID = 40
CREATED_AT = '2026-01-01 10:00:00'
OPTED_OUT_AT = '2026-02-01 10:00:00'

# Methods that change a contact's subscription to a list.
CHANGES: dict[str, Callable[[MailingSubscription], bool]] = {
    'remove_from_mailing': lambda subscription: (
        subscription.remove_from_mailing(EMAIL, LIST_ID)
    ),
    'reactivate_subscription': lambda subscription: (
        subscription.reactivate_subscription(EMAIL, LIST_ID)
    ),
}


def subscription_domain() -> list[list[object]]:
    """
    Build the domain of the contact's subscription to the test list.

    :return: Domain that the client sends to Odoo.
    :rtype: list[list[object]]
    """
    return [['list_id', '=', LIST_ID], ['contact_id', '=', CONTACT_ID]]


def test_add_to_mailing_creates_contact_and_subscription(
    odoo: FakeOdoo,
) -> None:
    """The contact (with company) and its list subscription are created."""
    odoo.respond(CONTACT, 'search_read', [])
    odoo.respond(CONTACT, 'create', CONTACT_ID)
    odoo.respond(MODEL, 'search', [])
    odoo.respond(MODEL, 'create', SUBSCRIPTION_ID)

    MailingSubscription(**CREDENTIALS).add_to_mailing(
        'Contacto', EMAIL, LIST_ID, company_name='Empresa'
    )

    [contact] = odoo.calls_to(CONTACT, 'create')
    assert contact.args == [
        {'name': 'Contacto', 'email': EMAIL, 'company_name': 'Empresa'}
    ]
    [subscription] = odoo.calls_to(MODEL, 'create')
    assert subscription.args == [
        {'list_id': LIST_ID, 'contact_id': CONTACT_ID}
    ]


def test_add_to_mailing_does_not_duplicate_subscription(
    odoo: FakeOdoo,
) -> None:
    """If the contact is already subscribed, nothing is created."""
    odoo.respond(CONTACT, 'search_read', [{'id': CONTACT_ID}])
    odoo.respond(MODEL, 'search', [SUBSCRIPTION_ID])

    MailingSubscription(**CREDENTIALS).add_to_mailing(
        'Contacto', EMAIL, LIST_ID
    )

    [search] = odoo.calls_to(MODEL, 'search')
    assert search.args == [subscription_domain()]
    assert odoo.calls_to(CONTACT, 'create') == []
    assert odoo.calls_to(MODEL, 'create') == []


@pytest.mark.parametrize(
    ('reason', 'reasons_found', 'expected_values'),
    [
        (None, None, {'opt_out': True}),
        (
            'Otro',
            [{'id': REASON_ID, 'name': 'Otro'}],
            {'opt_out': True, 'opt_out_reason_id': REASON_ID},
        ),
        ('No existe', [], {'opt_out': True}),
        (
            REASON_ID,
            None,
            {'opt_out': True, 'opt_out_reason_id': REASON_ID},
        ),
    ],
)
def test_remove_from_mailing_marks_opt_out(
    odoo: FakeOdoo,
    reason: int | str | None,
    reasons_found: list[OdooValue] | None,
    expected_values: dict[str, object],
) -> None:
    """opt_out is set, plus the given reason (ID or name) if it exists."""
    odoo.respond(CONTACT, 'search_read', [{'id': CONTACT_ID}])
    odoo.respond(MODEL, 'search', [SUBSCRIPTION_ID])
    if reasons_found is not None:
        odoo.respond(OPTOUT, 'search_read', reasons_found)
    odoo.respond(MODEL, 'write', ODOO_SUCCESS)

    removed = MailingSubscription(**CREDENTIALS).remove_from_mailing(
        EMAIL, LIST_ID, opt_out_reason=reason
    )

    assert removed is True
    [write] = odoo.calls_to(MODEL, 'write')
    assert write.args == [[SUBSCRIPTION_ID], expected_values]
    assert odoo.calls_to(MODEL, 'unlink') == []


def test_remove_from_mailing_without_opt_out_unlinks(odoo: FakeOdoo) -> None:
    """With opt_out=False, the subscription is deleted."""
    odoo.respond(CONTACT, 'search_read', [{'id': CONTACT_ID}])
    odoo.respond(MODEL, 'search', [SUBSCRIPTION_ID])
    odoo.respond(MODEL, 'unlink', ODOO_SUCCESS)

    removed = MailingSubscription(**CREDENTIALS).remove_from_mailing(
        EMAIL, LIST_ID, opt_out=False
    )

    assert removed is True
    [unlink] = odoo.calls_to(MODEL, 'unlink')
    assert unlink.args == [[SUBSCRIPTION_ID]]
    assert odoo.calls_to(MODEL, 'write') == []


def test_reactivate_subscription_clears_opt_out(odoo: FakeOdoo) -> None:
    """The subscription is reactivated; opt-out date and reason cleared."""
    odoo.respond(CONTACT, 'search_read', [{'id': CONTACT_ID, 'name': 'C'}])
    odoo.respond(MODEL, 'search', [SUBSCRIPTION_ID])
    odoo.respond(MODEL, 'write', ODOO_SUCCESS)

    reactivated = MailingSubscription(**CREDENTIALS).reactivate_subscription(
        EMAIL, LIST_ID
    )

    assert reactivated is True
    [write] = odoo.calls_to(MODEL, 'write')
    assert write.args == [
        [SUBSCRIPTION_ID],
        {
            'opt_out': False,
            'opt_out_datetime': False,
            'opt_out_reason_id': False,
        },
    ]


@pytest.mark.parametrize('method', sorted(CHANGES))
def test_changes_without_contact_raise(odoo: FakeOdoo, method: str) -> None:
    """Without a contact for that email, nothing is changed."""
    odoo.respond(CONTACT, 'search_read', [])
    subscription = MailingSubscription(**CREDENTIALS)

    with pytest.raises(OdooApiError, match='no está registrado'):
        CHANGES[method](subscription)
    assert odoo.calls_to(MODEL, 'search') == []


@pytest.mark.parametrize('method', sorted(CHANGES))
def test_changes_without_subscription_raise(
    odoo: FakeOdoo, method: str
) -> None:
    """Without a subscription to the list, nothing is changed."""
    odoo.respond(CONTACT, 'search_read', [{'id': CONTACT_ID}])
    odoo.respond(MODEL, 'search', [])
    subscription = MailingSubscription(**CREDENTIALS)

    with pytest.raises(OdooApiError, match='no tiene una suscripción'):
        CHANGES[method](subscription)
    assert odoo.calls_to(MODEL, 'write') == []
    assert odoo.calls_to(MODEL, 'unlink') == []


@pytest.mark.parametrize(('opt_out', 'active'), [(False, True), (True, False)])
def test_is_subscription_active(
    odoo: FakeOdoo, *, opt_out: bool, active: bool
) -> None:
    """The subscription is active if it is not marked as opt_out."""
    odoo.respond(CONTACT, 'search_read', [{'id': CONTACT_ID}])
    odoo.respond(
        MODEL, 'search_read', [{'id': SUBSCRIPTION_ID, 'opt_out': opt_out}]
    )

    result = MailingSubscription(**CREDENTIALS).is_subscription_active(
        EMAIL, LIST_ID
    )

    assert result is active
    [search] = odoo.calls_to(MODEL, 'search_read')
    assert search.args == [subscription_domain()]


def test_is_subscription_active_without_contact_raises(
    odoo: FakeOdoo,
) -> None:
    """A missing contact for that email is an error, not an opt-out."""
    odoo.respond(CONTACT, 'search_read', [])

    with pytest.raises(OdooApiError, match='no tiene una suscripción'):
        MailingSubscription(**CREDENTIALS).is_subscription_active(
            EMAIL, LIST_ID
        )


def test_is_subscription_active_without_subscription_raises(
    odoo: FakeOdoo,
) -> None:
    """A missing subscription to the list is an error, not an opt-out."""
    odoo.respond(CONTACT, 'search_read', [{'id': CONTACT_ID}])
    odoo.respond(MODEL, 'search_read', [])

    with pytest.raises(OdooApiError, match='No se encontró la suscripción'):
        MailingSubscription(**CREDENTIALS).is_subscription_active(
            EMAIL, LIST_ID
        )


def test_get_emails_from_list_active_contacts(odoo: FakeOdoo) -> None:
    """Active contacts are returned with subscription and opt-out reason."""
    odoo.respond(
        MODEL,
        'search_read',
        [
            {
                'id': SUBSCRIPTION_ID,
                'contact_id': [CONTACT_ID, 'Contacto'],
                'opt_out': False,
                'opt_out_reason_id': False,
                'create_date': CREATED_AT,
                'opt_out_datetime': False,
            },
            {
                'id': OTHER_SUBSCRIPTION_ID,
                'contact_id': [MISSING_CONTACT_ID, 'Eliminado'],
                'opt_out': False,
                'opt_out_reason_id': False,
                'create_date': CREATED_AT,
                'opt_out_datetime': False,
            },
        ],
    )
    odoo.respond(
        CONTACT,
        'search_read',
        [{'name': 'Contacto', 'email': EMAIL, 'company_name': False}],
        [],
    )

    contacts = MailingSubscription(**CREDENTIALS).get_emails_from_list(LIST_ID)

    assert contacts == [
        {
            'subscription_id': SUBSCRIPTION_ID,
            'contact_id': CONTACT_ID,
            'name': 'Contacto',
            'email': EMAIL,
            'company_name': False,
            'opt_out': False,
            'opt_out_reason_id': None,
            'opt_out_reason_name': None,
            'subscribed_at': CREATED_AT,
            'unsubscribed_at': False,
        }
    ]
    [search] = odoo.calls_to(MODEL, 'search_read')
    assert search.args == [
        [['list_id', '=', LIST_ID], ['opt_out', '=', False]]
    ]


def test_get_emails_from_list_including_opted_out(odoo: FakeOdoo) -> None:
    """With include_opted_out, opt-outs are included with their reason."""
    odoo.respond(
        MODEL,
        'search_read',
        [
            {
                'id': SUBSCRIPTION_ID,
                'contact_id': [CONTACT_ID, 'Contacto'],
                'opt_out': True,
                'opt_out_reason_id': [REASON_ID, 'Otro'],
                'create_date': CREATED_AT,
                'opt_out_datetime': OPTED_OUT_AT,
            },
            {'id': OTHER_SUBSCRIPTION_ID, 'contact_id': False},
        ],
    )
    odoo.respond(CONTACT, 'search_read', [{'name': 'Contacto'}])

    contacts = MailingSubscription(**CREDENTIALS).get_emails_from_list(
        LIST_ID, include_opted_out=True
    )

    assert contacts == [
        {
            'subscription_id': SUBSCRIPTION_ID,
            'contact_id': CONTACT_ID,
            'name': 'Contacto',
            'email': '',
            'company_name': '',
            'opt_out': True,
            'opt_out_reason_id': REASON_ID,
            'opt_out_reason_name': 'Otro',
            'subscribed_at': CREATED_AT,
            'unsubscribed_at': OPTED_OUT_AT,
        }
    ]
    [search] = odoo.calls_to(MODEL, 'search_read')
    assert search.args == [[['list_id', '=', LIST_ID]]]


def test_get_subscriptions_by_email(odoo: FakeOdoo) -> None:
    """The contact's active lists are returned with the opt-out reason."""
    odoo.respond(CONTACT, 'search_read', [{'id': CONTACT_ID}])
    odoo.respond(
        MODEL,
        'search_read',
        [
            {
                'id': SUBSCRIPTION_ID,
                'list_id': [LIST_ID, 'Noticias'],
                'opt_out': False,
                'opt_out_reason_id': False,
                'create_date': CREATED_AT,
                'opt_out_datetime': False,
            },
            {
                'id': OTHER_SUBSCRIPTION_ID,
                'list_id': [OTHER_LIST_ID, 'Ofertas'],
                'opt_out_reason_id': [REASON_ID, 'Otro'],
            },
        ],
    )

    subscriptions = MailingSubscription(
        **CREDENTIALS
    ).get_subscriptions_by_email(EMAIL)

    assert subscriptions == [
        {
            'subscription_id': SUBSCRIPTION_ID,
            'list_id': LIST_ID,
            'list_name': 'Noticias',
            'opt_out': False,
            'opt_out_reason_id': None,
            'opt_out_reason_name': None,
            'subscribed_at': CREATED_AT,
            'unsubscribed_at': False,
        },
        {
            'subscription_id': OTHER_SUBSCRIPTION_ID,
            'list_id': OTHER_LIST_ID,
            'list_name': 'Ofertas',
            'opt_out': False,
            'opt_out_reason_id': REASON_ID,
            'opt_out_reason_name': 'Otro',
            'subscribed_at': None,
            'unsubscribed_at': None,
        },
    ]
    [search] = odoo.calls_to(MODEL, 'search_read')
    assert search.args == [
        [['contact_id', '=', CONTACT_ID], ['opt_out', '=', False]]
    ]


def test_get_subscriptions_by_email_including_opted_out(
    odoo: FakeOdoo,
) -> None:
    """With include_opted_out, opted-out subscriptions are not filtered."""
    odoo.respond(CONTACT, 'search_read', [{'id': CONTACT_ID}])
    odoo.respond(MODEL, 'search_read', [])

    subscriptions = MailingSubscription(
        **CREDENTIALS
    ).get_subscriptions_by_email(EMAIL, include_opted_out=True)

    assert subscriptions == []
    [search] = odoo.calls_to(MODEL, 'search_read')
    assert search.args == [[['contact_id', '=', CONTACT_ID]]]


def test_get_subscriptions_by_email_without_contact(odoo: FakeOdoo) -> None:
    """Without a contact for that email, an empty list is returned."""
    odoo.respond(CONTACT, 'search_read', [])

    subscriptions = MailingSubscription(
        **CREDENTIALS
    ).get_subscriptions_by_email(EMAIL)

    assert subscriptions == []
    assert odoo.calls_to(MODEL, 'search_read') == []
