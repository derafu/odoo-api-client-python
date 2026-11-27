"""
Integration tests for the mailing subscriptions.

They modify the subscription of the test contact. They are defined in
alphabetical order, the same order they ran in with unittest, to leave
the subscription in the same final state (opted out).
"""

from collections.abc import Mapping, Sequence
from os import getenv

import pytest

from odoo_api_client.models.mailing.subscription import MailingSubscription
from tests.integration.environment import required_env

pytestmark = pytest.mark.integration


@pytest.fixture(scope='module')
def client() -> MailingSubscription:
    """
    Create a mailing subscription client with the environment credentials.

    :return: MailingSubscription client.
    :rtype: MailingSubscription
    """
    return MailingSubscription()


def print_items(
    title: str, label: str, items: Sequence[Mapping[str, object]]
) -> None:
    """
    Print a list of subscriptions or contacts, field by field.

    :param str title: Title of the list.
    :param str label: Name of each item (e.g. ``Suscripción``).
    :param list items: Items to print.
    """
    print(f'{title}: {len(items)}')
    for index, item in enumerate(items, 1):
        print(f'  {label} {index}:')
        for key, value in item.items():
            print(f'    - {key}: {value}')


def test_add_to_mailing(client: MailingSubscription, *, verbose: bool) -> None:
    """The test contact is subscribed to the list (creates Odoo data)."""
    contact_email = required_env('TEST_ODOO_MAILING_CONTACT_EMAIL')
    list_id = int(required_env('TEST_ODOO_MAILING_SUBSCRIPTION_LIST_ID'))

    client.add_to_mailing('[TEST] - Odoo', contact_email, list_id)

    # The subscription exists (if it was already opted out, it stays so).
    subscriptions = client.get_subscriptions_by_email(
        contact_email, include_opted_out=True
    )
    assert list_id in {sub['list_id'] for sub in subscriptions}
    if verbose:
        print(
            'test_add_to_mailing() Se ha añadido correctamente el '
            'contacto al listado de correos'
        )


def test_get_emails_from_list(
    client: MailingSubscription, *, verbose: bool
) -> None:
    """The list contacts are returned, active only and with opt-outs."""
    list_id = int(required_env('TEST_ODOO_MAILING_SUBSCRIPTION_LIST_ID'))

    contacts = client.get_emails_from_list(list_id, include_opted_out=False)
    all_contacts = client.get_emails_from_list(list_id, include_opted_out=True)

    assert all(contact['opt_out'] is False for contact in contacts)
    assert len(all_contacts) >= len(contacts)
    if verbose:
        print_items(
            'test_get_emails_from_list() Contactos activos encontrados',
            'Contacto',
            contacts,
        )
        print_items(
            'test_get_emails_from_list() Total de contactos '
            '(incluyendo opt-out)',
            'Contacto',
            all_contacts,
        )


def test_get_subscriptions_by_email(
    client: MailingSubscription, *, verbose: bool
) -> None:
    """The contact's lists are returned, active only and with opt-outs."""
    contact_email = required_env('TEST_ODOO_MAILING_CONTACT_EMAIL')

    subscriptions = client.get_subscriptions_by_email(
        contact_email, include_opted_out=False
    )
    all_subscriptions = client.get_subscriptions_by_email(
        contact_email, include_opted_out=True
    )

    assert all(sub['opt_out'] is False for sub in subscriptions)
    assert len(all_subscriptions) >= len(subscriptions)
    if verbose:
        print_items(
            'test_get_subscriptions_by_email() Suscripciones activas '
            'encontradas',
            'Suscripción',
            subscriptions,
        )
        print_items(
            'test_get_subscriptions_by_email() Total de suscripciones '
            '(incluyendo opt-out)',
            'Suscripción',
            all_subscriptions,
        )


def test_is_subscription_active(
    client: MailingSubscription, *, verbose: bool
) -> None:
    """The status of the contact's subscription to the list is reported."""
    contact_email = required_env('TEST_ODOO_MAILING_CONTACT_EMAIL')
    list_id = int(required_env('TEST_ODOO_MAILING_SUBSCRIPTION_LIST_ID'))

    is_active = client.is_subscription_active(contact_email, list_id)

    subscriptions = client.get_subscriptions_by_email(
        contact_email, include_opted_out=True
    )
    [subscription] = [
        sub for sub in subscriptions if sub['list_id'] == list_id
    ]
    assert is_active is (subscription['opt_out'] is False)
    if verbose:
        status = 'activa' if is_active else 'inactiva'
        print(f'test_is_subscription_active() La suscripción está: {status}')


def test_reactivate_subscription(
    client: MailingSubscription, *, verbose: bool
) -> None:
    """The contact's subscription is reactivated (modifies Odoo data)."""
    contact_email = required_env('TEST_ODOO_MAILING_CONTACT_EMAIL')
    list_id = int(required_env('TEST_ODOO_MAILING_SUBSCRIPTION_LIST_ID'))

    result = client.reactivate_subscription(contact_email, list_id)

    assert result is True
    assert client.is_subscription_active(contact_email, list_id) is True
    if verbose:
        print('test_reactivate_subscription() Suscripción reactivada')


def test_remove_from_mailing(
    client: MailingSubscription, *, verbose: bool
) -> None:
    """The contact is opted out, with the given reason if any."""
    contact_email = required_env('TEST_ODOO_MAILING_CONTACT_EMAIL')
    list_id = int(required_env('TEST_ODOO_MAILING_SUBSCRIPTION_LIST_ID'))
    reason_id = getenv('TEST_ODOO_MAILING_UNSUBSCRIPTION_REASON_ID', '')
    reason_name = getenv('TEST_ODOO_MAILING_UNSUBSCRIPTION_REASON_NAME', '')
    reason_id = reason_id.strip()
    reason_name = reason_name.strip()
    if reason_id and reason_name:
        pytest.skip(
            'Se especificaron TEST_ODOO_MAILING_UNSUBSCRIPTION_REASON_ID y '
            'TEST_ODOO_MAILING_UNSUBSCRIPTION_REASON_NAME. Usar solo uno.'
        )
    reason: int | str | None = None
    if reason_name:
        reason = reason_name
    elif reason_id:
        reason = int(reason_id)

    result = client.remove_from_mailing(
        contact_email, list_id, opt_out=True, opt_out_reason=reason
    )

    assert result is True
    assert client.is_subscription_active(contact_email, list_id) is False
    if verbose:
        print(
            'test_remove_from_mailing() Se ha dado de baja correctamente '
            'el contacto del listado de correos'
        )
        if reason is not None:
            print(f'  - Con motivo de exclusión ({reason})')
