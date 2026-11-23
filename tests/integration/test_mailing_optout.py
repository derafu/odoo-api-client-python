#
# Odoo: Cliente de API en Python - Pruebas.
# Copyright (C) Dinn Odoo <https://www.dinnodoo.com>
#

"""Pruebas de integración de los motivos de exclusión de mailing."""

import pytest

from odoo_api_client.models.mailing.optout import MailingSubscriptionOptout

pytestmark = pytest.mark.integration

# Largo del nombre usado en la búsqueda parcial.
PARTIAL_NAME_LENGTH = 3


@pytest.fixture(scope='module')
def client() -> MailingSubscriptionOptout:
    """
    Cliente de motivos de exclusión con las credenciales del entorno.

    :return: Cliente de MailingSubscriptionOptout.
    :rtype: MailingSubscriptionOptout
    """
    return MailingSubscriptionOptout()


def test_find_by_name(
    client: MailingSubscriptionOptout, *, verbose: bool
) -> None:
    """Busca un motivo de exclusión por su nombre completo y parcial."""
    all_reasons = client.get_all_reasons()
    if not all_reasons:
        pytest.skip('No hay motivos de exclusión configurados en Odoo.')
    first_reason_name = all_reasons[0]['name']
    assert isinstance(first_reason_name, str)

    found_reasons = client.find_by_name(first_reason_name)
    partial_name = first_reason_name[:PARTIAL_NAME_LENGTH]
    partial_results = client.find_by_name(partial_name)

    assert found_reasons, 'Debería encontrar al menos un motivo'
    assert found_reasons[0]['name'] == first_reason_name
    assert partial_results, 'La búsqueda parcial debería encontrar motivos'
    if verbose:
        print('test_find_by_name() Búsqueda exitosa:')
        print(f'  Nombre buscado: {first_reason_name}')
        print(f'  Resultados encontrados: {len(found_reasons)}')
        for reason in found_reasons:
            print(f'    - ID: {reason["id"]}, Nombre: {reason["name"]}')
        print(
            f'  Búsqueda parcial con "{partial_name}": '
            f'{len(partial_results)} resultados'
        )


def test_get_all_reasons(
    client: MailingSubscriptionOptout, *, verbose: bool
) -> None:
    """Obtiene todos los motivos de exclusión configurados."""
    reasons = client.get_all_reasons()

    assert all('id' in reason and 'name' in reason for reason in reasons)
    if verbose:
        print(
            'test_get_all_reasons() Motivos de exclusión encontrados: '
            f'{len(reasons)}'
        )
        for reason in reasons:
            print(f'  - ID: {reason["id"]}, Nombre: {reason["name"]}')
        if not reasons:
            print(
                '  ⚠ No hay motivos configurados. Créalos en: '
                'Configuración > Email Marketing > Motivos de exclusión'
            )
