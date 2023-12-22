#!/usr/bin/python3
# -*- coding: utf-8 -*-

import os
import sys

# Configuración del path para importar correctamente las clases
app_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, app_dir)

from odoo.api_client.odoo.account import Account
from odoo.api_client.exceptions import OdooApiException

def main():
    """
    Función principal para ejecutar operaciones de la clase Account.
    """
    # Configuración de las credenciales de la API de Odoo
    api_host = 'https://tu-servidor-odoo.com'  #NOTE: Reemplaza con la URL de tu servidor Odoo
    api_database = 'tu_base_de_datos'  #NOTE: Reemplaza con el nombre de tu base de datos Odoo
    api_user = 'tu_usuario'  #NOTE: Reemplaza con tu usuario Odoo
    api_password = 'tu_contraseña'  #NOTE: Reemplaza con tu contraseña Odoo

    # Crear una instancia de la clase Account
    account_instance = Account(api_host, api_database, api_user, api_password)

    # ID de la factura que queremos obtener
    account_id = 10  # NOTE: Reemplaza con un ID de factura real

    # Caso 1: Obtener los detalles de una factura
    try:
        account_details = account_instance.get_account(account_id)
        print("Detalles de la Factura (ID: {}):".format(account_id))
        print(account_details)
    except OdooApiException as e:
        print("Error al obtener detalles de la factura:", e)
    print()

    # Caso 2: Obtener cantidad de facturas
    account_status = 'posted'
    try:
        account_count = account_instance.search_count_account([['state', '=', account_status]])
        print("Cantidad de facturas con estado {}:".format(account_status))
        print(account_count)
    except OdooApiException as e:
        print("Error al obtener la cantidad de facturas:", e)

if __name__ == '__main__':
    main()
