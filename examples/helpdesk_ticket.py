#!/usr/bin/python3
# -*- coding: utf-8 -*-


import os
import sys
import base64

# Configuración del path para importar correctamente las clases
app_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, app_dir)

from odoo_api_client.models.helpdesk.helpdesk_ticket import HelpdeskTicket
from odoo_api_client.exceptions import OdooApiException


def main(team_email, tag_id):
    """
    Función principal para ejecutar operaciones de la clase HelpdeskTicket.
    """
    # Configuración de las credenciales de la API de Odoo
    api_host = os.getenv('ODOO_API_HOST')
    api_database = os.getenv('ODOO_API_DATABASE')
    api_user = os.getenv('ODOO_API_USER')
    api_password = os.getenv('ODOO_API_PASSWORD')

    # Crear una instancia de la clase HelpdeskTicket
    helpdesk_ticket_instance = HelpdeskTicket(api_host, api_database, api_user, api_password)

    # Datos del ticket
    partner_name = 'Nicolás'
    partner_email = 'test@test.cl'
    topic = 'Soporte con la plataforma'
    subject = 'Error en el archivo'
    message = 'Hay un error en el API Client'
    team_email = team_email
    extra_data = {
        'tag_ids': [tag_id]
    }
    contenido_archivo = 'Este es un ejemplo de texto para el archivo adjunto.'
    contenido_archivo_codificado = base64.b64encode(contenido_archivo.encode())
    attachments = [
        {
            'file_name': 'archivo_test.txt',
            'file_content': contenido_archivo_codificado
        }
    ]
    # Crear un ticket
    try:
        # La función create_ticket debe devolver un diccionario con los detalles del ticket creado
        ticket = helpdesk_ticket_instance.create_ticket(
            partner_name, partner_email, topic, subject, message, team_email, attachments, extra_data
        )
        print("ID del Ticket Creado: {id}".format(id=ticket['id']))
    except OdooApiException as e:
        print("Error al crear el ticket:", e)
        return
    print()

    # Obtener los detalles de un ticket
    try:
        ticket_id = ticket['id']  # Se asume que 'ticket' contiene la clave 'id'
        ticket_data = helpdesk_ticket_instance.read(domains = [ticket_id])
        print("Detalles del Ticket (ID: {id}):".format(id=ticket_id))
        print(ticket_data)
    except OdooApiException as e:
        print("Error al obtener detalles del ticket:", e)
    print()

if __name__ == '__main__':
    main(
        team_email = 'helpdesk+apigateway@sasco.cl',
        tag_id = 1
    )
