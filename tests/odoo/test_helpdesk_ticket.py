#
# Odoo: Cliente de API en Python - Pruebas Unitarias.
# Copyright (C) Dinn Odoo <https://www.dinnodoo.com>
#

"""Pruebas unitarias para el modelo de tickets de soporte."""

import base64
import unittest
from os import getenv

from odoo_api_client import ApiException
from odoo_api_client.models.helpdesk.helpdesk_ticket import HelpdeskTicket


class TestHelpdeskTicket(unittest.TestCase):

    """Pruebas para el modelo HelpdeskTicket."""

    @classmethod
    def setUpClass(cls):
        cls.verbose = bool(int(getenv('TEST_VERBOSE', '0')))
        cls.client = HelpdeskTicket()

    def test_create_helpdesk_ticket(self):
        partner_email = getenv(
            'TEST_ODOO_HELPDESK_TICKET_PARTNER_EMAIL', ''
        ).strip()
        team_id = getenv(
            'TEST_ODOO_HELPDESK_TICKET_TEAM_ID', ''
        ).strip()
        if partner_email == '':
            print(
                'test_create_helpdesk_ticket(): no se espicificó '
                'TEST_ODOO_HELPDESK_TICKET_PARTNER_EMAIL.'
            )
            return
        if team_id == '':
            print(
                'test_create_helpdesk_ticket(): no se espicificó '
                'TEST_ODOO_HELPDESK_TICKET_TEAM_ID.'
            )
            return
        try:
            # Datos del ticket
            partner_name = '[TEST] - Nicolás'
            topic = 1 # Soporte con la plataforma
            subject = '[TEST] - Error en el archivo'
            message = '[TEST] - Hay un error en el API Client'
            contenido_archivo = (
                'Este es un ejemplo de texto para el archivo adjunto.'
            )
            contenido_archivo_codificado = base64.b64encode(
                contenido_archivo.encode()
            )
            attachments = [{
                'file_name': 'archivo_test.txt',
                'file_content': contenido_archivo_codificado
            }]
            extra_data = {
                'tag_ids': [1],
                'priority': '3'
            }
            # La función create_ticket debe devolver un diccionario
            # con los detalles del ticket creado
            ticket = self.client.create_ticket(
                partner_name,
                partner_email,
                topic,
                subject,
                message,
                team_id,
                attachments,
                extra_data
            )
            if self.verbose:
                print(
                    "test_get_account_move() ID del Ticket Creado: "
                    "{id}".format(id=ticket['id'])
                )
                print('Ticket Creado ', ticket)
        except ApiException as e:
            self.fail(f"ApiException: {e}")

    def test_list_helpdesk_ticket(self):
        partner_email = getenv(
            'TEST_ODOO_HELPDESK_TICKET_PARTNER_EMAIL', ''
        ).strip()
        try:
            helpdesk_ticket = self.client.search_read(
                [['partner_email', '=', partner_email]],
                action_data = {'limit': 2}
            )
            if self.verbose:
                print(
                    'test_list_helpdesk_ticket(): Información ',
                    helpdesk_ticket
                )
        except ApiException as e:
            self.fail(f"ApiException: {e}")
