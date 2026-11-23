#
# Odoo: Cliente de API en Python - Pruebas.
# Copyright (C) Dinn Odoo <https://www.dinnodoo.com>
#

"""
Pruebas de integración de las suscripciones de mailing.

Modifican la suscripción del contacto de prueba. Se definen en orden
alfabético, el mismo en que se ejecutaban con unittest, para dejar la
suscripción en el mismo estado final (dada de baja).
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
    Cliente de suscripciones de mailing con las credenciales del entorno.

    :return: Cliente de MailingSubscription.
    :rtype: MailingSubscription
    """
    return MailingSubscription()


def print_items(
    title: str, label: str, items: Sequence[Mapping[str, object]]
) -> None:
    """
    Muestra un listado de suscripciones o contactos, campo por campo.

    :param str title: Título del listado.
    :param str label: Nombre de cada elemento (ej. ``Suscripción``).
    :param list items: Elementos a mostrar.
    """
    print(f'{title}: {len(items)}')
    for index, item in enumerate(items, 1):
        print(f'  {label} {index}:')
        for key, value in item.items():
            print(f'    - {key}: {value}')


def test_add_to_mailing(client: MailingSubscription, *, verbose: bool) -> None:
    """Suscribe el contacto de prueba a la lista (crea datos en Odoo)."""
    contact_email = required_env('TEST_ODOO_MAILING_CONTACT_EMAIL')
    list_id = int(required_env('TEST_ODOO_MAILING_SUBSCRIPTION_LIST_ID'))

    client.add_to_mailing('[TEST] - Odoo', contact_email, list_id)

    # La suscripción existe (si ya estaba dada de baja, sigue así).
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
    """Obtiene los contactos de la lista, activos y con las bajas."""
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
    """Obtiene las listas del contacto, activas y con las bajas."""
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
    """Consulta si la suscripción del contacto a la lista está activa."""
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
    """Reactiva la suscripción del contacto (modifica datos en Odoo)."""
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
    """Da de baja al contacto, con el motivo indicado si lo hay."""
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
