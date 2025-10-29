#
# Odoo: Cliente de API en Python - Pruebas Unitarias.
# Copyright (C) Dinn Odoo <https://www.dinnodoo.com>
#

"""Pruebas unitarias para el modelo MailingSubscription."""

import unittest
from os import getenv

from odoo_api_client import ApiException
from odoo_api_client.models.mailing.subscription import MailingSubscription


class TestMailingSubscription(unittest.TestCase):

    """
    Clase de prueba para MailingSubscription.

    Esta clase utiliza el módulo `unittest` para probar la
    integración y funcionalidad del modelo `mailing.subscription`.
    """

    @classmethod
    def setUpClass(cls):
        """
        Configuración inicial antes de todas las pruebas.

        La configuración incluye la obtención del cliente
        `MailingSubscription` y la activación del modo verboso si se
        especifica.
        """
        cls.verbose = bool(int(getenv('TEST_VERBOSE', '0')))
        cls.client = MailingSubscription()

    def test_add_to_mailing(self):
        """
        Prueba para agregar un contacto a una lista de mailing.

        Esta prueba verifica que se pueda añadir correctamente un
        contacto a una lista de correos. Si el correo del contacto o
        el ID de la lista no están especificados en las variables de
        entorno, la prueba se detiene con un mensaje de aviso.

        La prueba captura cualquier `ApiException` lanzada durante la
        ejecución y falla en caso de que ocurra una excepción.
        """
        contact_email = getenv(
            'TEST_ODOO_MAILING_CONTACT_EMAIL', ''
        ).strip()
        list_id = getenv(
            'TEST_ODOO_MAILING_SUBSCRIPTION_LIST_ID', ''
        ).strip()
        # Verifica si se proporcionaron las vars de entorno necesarias.
        if contact_email == '':
            print(
                'test_add_to_mailing(): no se espicificó '
                'TEST_ODOO_MAILING_CONTACT_EMAIL.'
            )
            return
        if list_id == '':
            print(
                'test_add_to_mailing(): no se espicificó '
                'TEST_ODOO_MAILING_SUBSCRIPTION_LIST_ID.'
            )
            return
        try:
            # Añade el contacto a la lista de mailing.
            name = '[TEST] - Odoo'
            self.client.add_to_mailing(
                name,
                contact_email,
                int(list_id)
            )
            # Imprime un mensaje de éxito si se activó el modo verboso.
            if self.verbose:
                print(
                    'test_add_to_mailing() Se ha añadido '
                    'correctamente el contacto al listado de correos'
                )
        except ApiException as e:
            # Falla la prueba si ocurre una excepción de la API.
            self.fail(f'ApiException: {e}')

    def test_remove_from_mailing(self):
        """
        Prueba para dar de baja un contacto de una lista de mailing.

        Esta prueba verifica que se pueda dar de baja correctamente un
        contacto de una lista de correos. Si el correo del contacto o
        el ID de la lista no están especificados en las variables de
        entorno, la prueba se detiene con un mensaje de aviso.

        La prueba captura cualquier `ApiException` lanzada durante la
        ejecución y falla en caso de que ocurra una excepción.
        """
        contact_email = getenv(
            'TEST_ODOO_MAILING_CONTACT_EMAIL',
            ''
        ).strip()
        list_id = getenv(
            'TEST_ODOO_MAILING_SUBSCRIPTION_LIST_ID',
            ''
        ).strip()
        # Verifica si se proporcionaron las variables de entorno.
        if contact_email == '':
            print(
                'test_remove_from_mailing(): no se espicificó '
                'TEST_ODOO_MAILING_CONTACT_EMAIL.'
            )
            return
        if list_id == '':
            print(
                'test_remove_from_mailing(): no se espicificó '
                'TEST_ODOO_MAILING_SUBSCRIPTION_LIST_ID.'
            )
            return
        try:
            # Obtener el motivo de exclusión si está definido.
            reason_id = getenv(
                'TEST_ODOO_MAILING_UNSUBSCRIPTION_REASON_ID',
                ''
            ).strip()
            reason_name = getenv(
                'TEST_ODOO_MAILING_UNSUBSCRIPTION_REASON_NAME',
                ''
            ).strip()
            # Validar que no se especifiquen ambos.
            if reason_id and reason_name:
                print(
                    'test_remove_from_mailing(): se especificaron '
                    'ambos REASON_ID y REASON_NAME. Usar solo uno.'
                )
                return
            # Da de baja el contacto de la lista de mailing.
            if reason_name:
                # Con motivo de exclusión (por nombre).
                result = self.client.remove_from_mailing(
                    contact_email,
                    int(list_id),
                    opt_out=True,
                    opt_out_reason=reason_name
                )
                reason_info = 'nombre: %s' % reason_name
            elif reason_id:
                # Con motivo de exclusión (por ID).
                result = self.client.remove_from_mailing(
                    contact_email,
                    int(list_id),
                    opt_out=True,
                    opt_out_reason=int(reason_id)
                )
                reason_info = 'ID: %s' % reason_id
            else:
                # Sin motivo de exclusión.
                result = self.client.remove_from_mailing(
                    contact_email,
                    int(list_id),
                    opt_out=True
                )
                reason_info = None
            # Verifica que la operación fue exitosa.
            self.assertTrue(
                result,
                'No se pudo dar de baja el contacto de la lista'
            )
            # Imprime un mensaje de éxito si se activó el modo verbose
            if self.verbose:
                print(
                    'test_remove_from_mailing() Se ha dado de baja '
                    'correctamente el contacto del listado de correos'
                )
                if reason_info:
                    print(
                        '  - Con motivo de exclusión (%s)' % reason_info
                    )
        except ApiException as e:
            # Falla la prueba si ocurre una excepción de la API.
            self.fail(f'ApiException: {e}')

    def test_get_subscriptions_by_email(self):
        """
        Prueba para obtener las listas de un contacto.

        Esta prueba verifica que se puedan obtener correctamente todas
        las listas de mailing a las que está suscrito un contacto
        basándose en su correo electrónico. Si el correo del contacto
        no está especificado en las variables de entorno, la prueba se
        detiene con un mensaje de aviso.

        La prueba captura cualquier `ApiException` lanzada durante la
        ejecución y falla en caso de que ocurra una excepción.
        """
        contact_email = getenv(
            'TEST_ODOO_MAILING_CONTACT_EMAIL',
            ''
        ).strip()
        # Verifica si se proporcionó la variable de entorno necesaria.
        if contact_email == '':
            print(
                'test_get_subscriptions_by_email(): no se espicificó '
                'TEST_ODOO_MAILING_CONTACT_EMAIL.'
            )
            return
        try:
            # Obtiene las suscripciones activas del contacto.
            subscriptions = self.client.get_subscriptions_by_email(
                contact_email,
                include_opted_out=False
            )
            # Verifica que se haya obtenido una lista (puede estar vacía)
            self.assertIsInstance(
                subscriptions,
                list,
                'El resultado debe ser una lista'
            )
            # Imprime información si se activó el modo verbose.
            if self.verbose:
                print(
                    'test_get_subscriptions_by_email() '
                    'Suscripciones activas encontradas: %d' %
                    len(subscriptions)
                )
                for idx, sub in enumerate(subscriptions, 1):
                    print('  Suscripción %d:' % idx)
                    print(
                        '    - subscription_id: %s' % sub['subscription_id']
                    )
                    print('    - list_id: %s' % sub['list_id'])
                    print('    - list_name: %s' % sub['list_name'])
                    print('    - opt_out: %s' % sub['opt_out'])
                    print(
                        '    - opt_out_reason_id: %s' %
                        sub['opt_out_reason_id']
                    )
                    print(
                        '    - opt_out_reason_name: %s' %
                        sub['opt_out_reason_name']
                    )
                    print(
                        '    - subscribed_at: %s' % sub['subscribed_at']
                    )
                    print(
                        '    - unsubscribed_at: %s' % sub['unsubscribed_at']
                    )
            # Obtiene también las suscripciones con opt_out.
            all_subscriptions = self.client.get_subscriptions_by_email(
                contact_email,
                include_opted_out = True
            )
            if self.verbose:
                print(
                    'test_get_subscriptions_by_email() '
                    'Total de suscripciones '
                    '(incluyendo opt-out): %d' % len(all_subscriptions)
                )
                for idx, sub in enumerate(all_subscriptions, 1):
                    print('  Suscripción %d:' % idx)
                    print(
                        '    - subscription_id: %s' % sub['subscription_id']
                    )
                    print('    - list_id: %s' % sub['list_id'])
                    print('    - list_name: %s' % sub['list_name'])
                    print('    - opt_out: %s' % sub['opt_out'])
                    print(
                        '    - opt_out_reason_id: %s' %
                        sub['opt_out_reason_id']
                    )
                    print(
                        '    - opt_out_reason_name: %s' %
                        sub['opt_out_reason_name']
                    )
                    print(
                        '    - subscribed_at: %s' % sub['subscribed_at']
                    )
                    print(
                        '    - unsubscribed_at: %s' % sub['unsubscribed_at']
                    )
        except ApiException as e:
            # Falla la prueba si ocurre una excepción de la API.
            self.fail(f'ApiException: {e}')

    def test_is_subscription_active(self):
        """
        Prueba para verificar si una suscripción está activa.

        Esta prueba verifica que se pueda comprobar correctamente si un
        contacto tiene una suscripción activa en una lista de mailing
        específica. Si el correo del contacto o el ID de la lista no
        están especificados en las variables de entorno, la prueba se
        detiene con un mensaje de aviso.

        La prueba captura cualquier `ApiException` lanzada durante la
        ejecución y falla en caso de que ocurra una excepción.
        """
        contact_email = getenv(
            'TEST_ODOO_MAILING_CONTACT_EMAIL',
            ''
        ).strip()
        list_id = getenv(
            'TEST_ODOO_MAILING_SUBSCRIPTION_LIST_ID',
            ''
        ).strip()
        # Verifica si se proporcionaron las variables de entorno.
        if contact_email == '':
            print(
                'test_is_subscription_active(): no se espicificó '
                'TEST_ODOO_MAILING_CONTACT_EMAIL.'
            )
            return
        if list_id == '':
            print(
                'test_is_subscription_active(): no se espicificó '
                'TEST_ODOO_MAILING_SUBSCRIPTION_LIST_ID.'
            )
            return
        try:
            # Verifica si la suscripción está activa.
            is_active = self.client.is_subscription_active(
                contact_email,
                int(list_id)
            )
            # Verifica que el resultado sea un booleano.
            self.assertIsInstance(
                is_active,
                bool,
                'El resultado debe ser un booleano'
            )
            # Imprime información si se activó el modo verbose.
            if self.verbose:
                status = 'activa' if is_active else 'inactiva o no existe'
                print(
                    'test_is_subscription_active() '
                    'La suscripción está: %s' % status
                )
        except ApiException as e:
            # Falla la prueba si ocurre una excepción de la API.
            self.fail(f'ApiException: {e}')

    def test_reactivate_subscription(self):
        """
        Prueba para reactivar una suscripción desactivada.

        Esta prueba verifica que se pueda reactivar correctamente una
        suscripción que previamente fue marcada como opt_out. Si el
        correo del contacto o el ID de la lista no están especificados
        en las variables de entorno, la prueba se detiene con un
        mensaje de aviso.

        La prueba captura cualquier `ApiException` lanzada durante la
        ejecución y falla en caso de que ocurra una excepción.
        """
        contact_email = getenv(
            'TEST_ODOO_MAILING_CONTACT_EMAIL',
            ''
        ).strip()
        list_id = getenv(
            'TEST_ODOO_MAILING_SUBSCRIPTION_LIST_ID',
            ''
        ).strip()
        # Verifica si se proporcionaron las variables de entorno.
        if contact_email == '':
            print(
                'test_reactivate_subscription(): no se espicificó '
                'TEST_ODOO_MAILING_CONTACT_EMAIL.'
            )
            return
        if list_id == '':
            print(
                'test_reactivate_subscription(): no se espicificó '
                'TEST_ODOO_MAILING_SUBSCRIPTION_LIST_ID.'
            )
            return
        try:
            # Reactiva la suscripción del contacto a la lista.
            result = self.client.reactivate_subscription(
                contact_email,
                int(list_id)
            )
            # Verifica que la operación fue exitosa.
            self.assertTrue(
                result,
                'La reactivación debería retornar True'
            )
            # Imprime un mensaje de éxito si se activó el modo verbose.
            if self.verbose:
                print(
                    'test_reactivate_subscription() '
                    'Suscripción reactivada exitosamente'
                )
        except ApiException as e:
            # Si hay una excepción, imprimir el mensaje en verbose.
            if self.verbose:
                print(
                    'test_reactivate_subscription() '
                    f'Error: {e.message}'
                )
            # Falla la prueba si ocurre una excepción de la API.
            self.fail(f'ApiException: {e}')

    def test_get_emails_from_list(self):
        """
        Prueba para obtener todos los correos de una lista de mailing.

        Esta prueba verifica que se puedan obtener correctamente todos
        los contactos suscritos a una lista de mailing específica. Si
        el ID de la lista no está especificado en las variables de
        entorno, la prueba se detiene con un mensaje de aviso.

        La prueba captura cualquier `ApiException` lanzada durante la
        ejecución y falla en caso de que ocurra una excepción.
        """
        list_id = getenv(
            'TEST_ODOO_MAILING_SUBSCRIPTION_LIST_ID',
            ''
        ).strip()
        # Verifica si se proporcionó la variable de entorno necesaria.
        if list_id == '':
            print(
                'test_get_emails_from_list(): no se espicificó '
                'TEST_ODOO_MAILING_SUBSCRIPTION_LIST_ID.'
            )
            return
        try:
            # Obtiene los contactos activos de la lista.
            contacts = self.client.get_emails_from_list(
                int(list_id),
                include_opted_out=False
            )
            # Verifica que se haya obtenido una lista (puede estar vacía)
            self.assertIsInstance(
                contacts,
                list,
                'El resultado debe ser una lista'
            )
            # Imprime información si se activó el modo verbose.
            if self.verbose:
                print(
                    'test_get_emails_from_list() '
                    'Contactos activos encontrados: %d' % len(contacts)
                )
                for idx, contact in enumerate(contacts, 1):
                    print('  Contacto %d:' % idx)
                    print(
                        '    - subscription_id: %s' %
                        contact['subscription_id']
                    )
                    print('    - contact_id: %s' % contact['contact_id'])
                    print('    - name: %s' % contact['name'])
                    print('    - email: %s' % contact['email'])
                    print(
                        '    - company_name: %s' % contact['company_name']
                    )
                    print('    - opt_out: %s' % contact['opt_out'])
                    print(
                        '    - opt_out_reason_id: %s' %
                        contact['opt_out_reason_id']
                    )
                    print(
                        '    - opt_out_reason_name: %s' %
                        contact['opt_out_reason_name']
                    )
                    print(
                        '    - subscribed_at: %s' % contact['subscribed_at']
                    )
                    print(
                        '    - unsubscribed_at: %s' %
                        contact['unsubscribed_at']
                    )
            # Obtiene también los contactos con opt_out.
            all_contacts = self.client.get_emails_from_list(
                int(list_id),
                include_opted_out=True
            )
            if self.verbose:
                print(
                    'test_get_emails_from_list() '
                    'Total de contactos (incluyendo opt-out): %d' %
                    len(all_contacts)
                )
                for idx, contact in enumerate(all_contacts, 1):
                    print('  Contacto %d:' % idx)
                    print(
                        '    - subscription_id: %s' %
                        contact['subscription_id']
                    )
                    print('    - contact_id: %s' % contact['contact_id'])
                    print('    - name: %s' % contact['name'])
                    print('    - email: %s' % contact['email'])
                    print(
                        '    - company_name: %s' % contact['company_name']
                    )
                    print('    - opt_out: %s' % contact['opt_out'])
                    print(
                        '    - opt_out_reason_id: %s' %
                        contact['opt_out_reason_id']
                    )
                    print(
                        '    - opt_out_reason_name: %s' %
                        contact['opt_out_reason_name']
                    )
                    print(
                        '    - subscribed_at: %s' % contact['subscribed_at']
                    )
                    print(
                        '    - unsubscribed_at: %s' %
                        contact['unsubscribed_at']
                    )
        except ApiException as e:
            # Falla la prueba si ocurre una excepción de la API.
            self.fail(f'ApiException: {e}')
