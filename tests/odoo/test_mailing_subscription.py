#
# Odoo: Cliente de API en Python - Pruebas Unitarias.
# Copyright (C) Dinn Odoo <https://www.dinnodoo.com>
#

import unittest
import base64
from os import getenv
from odoo_api_client import ApiException
from odoo_api_client.models.mailing.subscription import MailingSubscription

class TestMailingSubscription(unittest.TestCase):
    """
    Clase de prueba para la funcionalidad de la clase `MailingSubscription`.

    Esta clase utiliza el módulo `unittest` para probar la integración y funcionalidad del modelo `mailing.subscription`.
    """
    @classmethod
    def setUpClass(cls):
        """
        Configuración inicial que se ejecuta una vez antes de todas las pruebas de la clase.

        La configuración incluye la obtención del cliente `MailingSubscription` y la activación del modo verboso si se especifica.
        """
        cls.verbose = bool(int(getenv('TEST_VERBOSE', 0)))
        cls.client = MailingSubscription()

    def test_add_to_mailing(self):
        """
        Prueba para agregar un contacto a una lista de mailing.

        Esta prueba verifica que se pueda añadir correctamente un contacto a una lista de correos.
        Si el correo del contacto o el ID de la lista no están especificados en las variables de entorno,
        la prueba se detiene con un mensaje de aviso.

        La prueba captura cualquier `ApiException` lanzada durante la ejecución y falla en caso de que ocurra una excepción.
        """
        contact_email = getenv('TEST_ODOO_MAILING_CONTACT_EMAIL', '').strip()
        list_id = getenv('TEST_ODOO_MAILING_SUBSCRIPTION_LIST_ID', '').strip()
        # Verifica si se proporcionaron las variables de entorno necesarias.
        if contact_email == '':
            print('test_add_to_mailing(): no se espicificó TEST_ODOO_MAILING_CONTACT_EMAIL.')
            return
        if list_id == '':
            print('test_add_to_mailing(): no se espicificó TEST_ODOO_MAILING_SUBSCRIPTION_LIST_ID.')
            return
        try:
            # Añade el contacto a la lista de mailing.
            name = '[TEST] - Odoo'
            self.client.add_to_mailing(
                name,
                contact_email,
                list_id
            )
            # Imprime un mensaje de éxito si se activó el modo verboso.
            if self.verbose:
                print("test_add_to_mailing() Se ha añadido correctamente el contacto al listado de correos")
        except ApiException as e:
            # Falla la prueba si ocurre una excepción de la API.
            self.fail(f"ApiException: {e}")
