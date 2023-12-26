#!/usr/bin/python3
# -*- coding: utf-8 -*-

import os
import sys

# Configuración del path para importar correctamente las clases
app_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, app_dir)

from odoo.api_client.odoo.helpdesk_ticket import HelpdeskTicket
from odoo.api_client.exceptions import OdooApiException

def main():
    """
    Función principal para ejecutar operaciones de la clase HelpdeskTicket.
    """
    # Configuración de las credenciales de la API de Odoo
    api_host = 'https://tu-servidor-odoo.com'  # Reemplaza con la URL de tu servidor Odoo
    api_database = 'tu_base_de_datos'  # Reemplaza con el nombre de tu base de datos Odoo
    api_user = 'tu_usuario'  # Reemplaza con tu usuario Odoo
    api_password = 'tu_contraseña'  # Reemplaza con tu contraseña Odoo

    # Crear una instancia de la clase HelpdeskTicket
    helpdesk_ticket_instance = HelpdeskTicket(api_host, api_database, api_user, api_password)

    # Crear un ticket
    try:
        partner_name = 'Nicolás'
        partner_email = 'test@test.cl'
        topic = 'Soporte con la plataforma'
        subject = 'Error en el Test'
        message = 'Hay un error en el API Client'
        team_id = 4
        extra_data = {
            'tag_ids': [1]
        }

        # La función create_ticket debe devolver un diccionario con los detalles del ticket creado
        ticket = helpdesk_ticket_instance.create_ticket(partner_name, partner_email, topic, subject, message, team_id, extra_data)
        print("ID del Ticket Creado: {}".format(ticket['id']))
    except OdooApiException as e:
        print("Error al crear el ticket:", e)
        return
    print()

    # Obtener los detalles de un ticket
    try:
        ticket_id = ticket['id']  # Se asume que 'ticket' contiene la clave 'id'
        ticket_data = helpdesk_ticket_instance.read([ticket_id])
        print("Detalles del Ticket (ID: {}):".format(ticket_id))
        print(ticket_data)
    except OdooApiException as e:
        print("Error al obtener detalles del ticket:", e)
    print()

if __name__ == '__main__':
    main()
