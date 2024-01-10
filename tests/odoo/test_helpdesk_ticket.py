import unittest
import base64
from os import getenv
from odoo_api_client.api_client import ApiException
from odoo_api_client.api_client.models.helpdesk.helpdesk_ticket import HelpdeskTicket

class TestAccountMove(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.verbose = bool(int(getenv('TEST_ODOO_VERBOSE', 0)))
        api_host = getenv('ODOO_API_HOST', '').strip()
        api_database = getenv('ODOO_API_DATABASE', '').strip()
        api_user = getenv('ODOO_API_USER', '').strip()
        api_password = getenv('ODOO_API_PASSWORD', '').strip()
        cls.client = HelpdeskTicket(api_host, api_database, api_user, api_password)

    def test_create_helpdesk_ticket(self):
        partner_email = getenv('TEST_ODOO_HELPDESK_TICKET_PARTNER_EMAIL', '').strip()
        team_email = getenv('TEST_ODOO_HELPDESK_TICKET_TEAM_EMAIL', '').strip()
        if partner_email == '':
            print('test_create_helpdesk_ticket(): no se espicificó TEST_ODOO_HELPDESK_TICKET_PARTNER_EMAIL.')
            return
        if partner_email == '':
            print('test_create_helpdesk_ticket(): no se espicificó TEST_ODOO_HELPDESK_TICKET_TEAM_EMAIL.')
            return
        try:
            # Datos del ticket
            partner_name = '[TEST] - Nicolás'
            topic = '[TEST] - Soporte con la plataforma'
            subject = '[TEST] -Error en el archivo'
            message = '[TEST] -Hay un error en el API Client'
            contenido_archivo = 'Este es un ejemplo de texto para el archivo adjunto.'
            contenido_archivo_codificado = base64.b64encode(contenido_archivo.encode())
            attachments = [{
                'file_name': 'archivo_test.txt',
                'file_content': contenido_archivo_codificado
            }]
            # La función create_ticket debe devolver un diccionario con los detalles del ticket creado
            ticket = self.client.create_ticket(
                partner_name, partner_email, topic, subject, message, team_email, attachments
            )
            if self.verbose:
                print("test_get_account_move() ID del Ticket Creado: {id}".format(id=ticket['id']))
                print('Ticket Creado ', ticket)
        except ApiException as e:
            self.fail(f"ApiException: {e}")

    def test_list_helpdesk_ticket(self):
        partner_email = getenv('TEST_ODOO_HELPDESK_TICKET_PARTNER_EMAIL', '').strip()
        try:
            helpdesk_ticket = self.client.search_read([['partner_email', '=', partner_email]], action_data = {'limit': 2})
            if self.verbose:
                print('test_list_helpdesk_ticket(): Información ', helpdesk_ticket)
        except ApiException as e:
            self.fail(f"ApiException: {e}")
