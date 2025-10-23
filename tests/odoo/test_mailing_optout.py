#
# Odoo: Cliente de API en Python - Pruebas Unitarias.
# Copyright (C) Dinn Odoo <https://www.dinnodoo.com>
#

"""Pruebas unitarias para el modelo MailingSubscriptionOptout."""

import unittest
from os import getenv

from odoo_api_client import ApiException
from odoo_api_client.models.mailing.optout import MailingSubscriptionOptout


class TestMailingOptout(unittest.TestCase):

    """
    Clase de prueba para MailingSubscriptionOptout.

    Esta clase utiliza el módulo `unittest` para probar la integración
    y funcionalidad del modelo `mailing.subscription.optout`,
    permitiendo gestionar los motivos de exclusión de listas de
    mailing.
    """

    @classmethod
    def setUpClass(cls):
        """
        Configuración inicial antes de todas las pruebas.

        La configuración incluye la obtención del cliente
        `MailingSubscriptionOptout` y la activación del modo verboso
        si se especifica.
        """
        cls.verbose = bool(int(getenv('TEST_VERBOSE', '0')))
        cls.client = MailingSubscriptionOptout()

    def test_get_all_reasons(self):
        """
        Prueba para obtener motivos de exclusión.

        Esta prueba verifica que se puedan obtener correctamente
        todos los motivos de exclusión (opt-out reasons) configurados
        en Odoo. Es útil para saber qué motivos están disponibles
        para usar al dar de baja contactos de listas de mailing.

        La prueba captura cualquier `ApiException` lanzada durante
        la ejecución y falla en caso de que ocurra una excepción.
        """
        try:
            # Obtiene todos los motivos de exclusión disponibles.
            reasons = self.client.get_all_reasons()
            # Verifica que se haya obtenido una lista.
            self.assertIsInstance(
                reasons,
                list,
                'El resultado debe ser una lista'
            )
            # Imprime información si se activó el modo verbose.
            if self.verbose:
                print(
                    'test_get_all_reasons() Motivos de exclusión '
                    'encontrados: %d' % len(reasons)
                )
                if reasons:
                    for reason in reasons:
                        print('  - ID: %(id)d, Nombre: %(name)s' % reason)
                else:
                    print(
                        '  ⚠ No hay motivos configurados. '
                        'Créalos en: Configuración > Email Marketing > '
                        'Motivos de exclusión'
                    )
        except ApiException as e:
            # Falla la prueba si ocurre una excepción de la API.
            self.fail(f'ApiException: {e}')

    def test_find_by_name(self):
        """
        Prueba para buscar un motivo de exclusión por nombre.

        Esta prueba verifica que se pueda buscar correctamente un
        motivo de exclusión por su nombre. Primero obtiene todos
        los motivos disponibles y luego intenta buscar el primero
        por nombre para verificar que la búsqueda funcione
        correctamente.

        Si no hay motivos configurados, la prueba se salta con un
        mensaje de aviso.

        La prueba captura cualquier `ApiException` lanzada durante
        la ejecución y falla en caso de que ocurra una excepción.
        """
        try:
            # Primero obtiene todos los motivos.
            all_reasons = self.client.get_all_reasons()
            # Si no hay motivos, salta la prueba.
            if len(all_reasons) == 0:
                print(
                    'test_find_by_name(): no hay motivos '
                    'configurados. Se salta la prueba.'
                )
                return
            # Busca el primer motivo por nombre.
            first_reason_name = all_reasons[0]['name']
            found_reasons = self.client.find_by_name(first_reason_name)
            # Verifica que se haya encontrado al menos uno.
            self.assertTrue(
                len(found_reasons) > 0,
                'Debería encontrar al menos un motivo'
            )
            # Verifica que el nombre coincida.
            self.assertEqual(
                found_reasons[0]['name'],
                first_reason_name,
                'El nombre del motivo debería coincidir'
            )
            # Imprime información si se activó el modo verbose.
            if self.verbose:
                print(
                    'test_find_by_name() Búsqueda exitosa:'
                )
                print('  Nombre buscado: %s' % first_reason_name)
                print('  Resultados encontrados: %d' % len(found_reasons))
                for reason in found_reasons:
                    print('    - ID: %(id)d, Nombre: %(name)s' % reason)
            # Prueba búsqueda parcial.
            partial_name = first_reason_name[:3] if len(
                first_reason_name
            ) > 3 else first_reason_name
            partial_results = self.client.find_by_name(partial_name)
            self.assertTrue(
                len(partial_results) > 0,
                'La búsqueda parcial debería encontrar resultados.'
            )
            if self.verbose:
                print(
                    '  Búsqueda parcial con "%s": %d resultados' %
                    (partial_name, len(partial_results))
                )
        except ApiException as e:
            # Falla la prueba si ocurre una excepción de la API.
            self.fail(f'ApiException: {e}')

