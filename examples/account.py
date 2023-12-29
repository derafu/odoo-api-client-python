#!/usr/bin/python3
# -*- coding: utf-8 -*-


import os
import sys

# Configuración del path para importar correctamente las clases
app_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, app_dir)

from odoo_api_client.models.account.move.account import Account
from odoo_api_client.exceptions import OdooApiException


def main(account_id, account_status):
    """
    Función principal para ejecutar operaciones de la clase Account.
    """
    # Configuración de las credenciales de la API de Odoo
    api_host = os.getenv('ODOO_API_HOST')
    api_database = os.getenv('ODOO_API_DATABASE')
    api_user = os.getenv('ODOO_API_USER')
    api_password = os.getenv('ODOO_API_PASSWORD')

    # Crear una instancia de la clase Account
    account_instance = Account(api_host, api_database, api_user, api_password)

    # Caso 1: Obtener los detalles de una factura por su ID
    try:
        account_details = account_instance.get_account(account_id)
        print("Detalles de la Factura (ID: {id}):".format(id=account_id))
        print(account_details)
    except OdooApiException as e:
        print("Error al obtener detalles de la factura:", e)
    print()

    # Caso 2: Obtener cantidad de facturas
    try:
        account_count = account_instance.search_count_account([['state', '=', account_status]])
        print("Cantidad de facturas con estado {status}:".format(status=account_status))
        print(account_count)
    except OdooApiException as e:
        print("Error al obtener la cantidad de facturas:", e)

if __name__ == '__main__':
    # NOTE: Ajustar los valores según sea necesario
    main(
        account_id = 10,            # ID de una factura real
        account_status = 'posted'   # Estado al que se desea obtener su cantidad de facturas
    )
