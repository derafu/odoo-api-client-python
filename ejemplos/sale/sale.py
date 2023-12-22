#!/usr/bin/python3
# -*- coding: utf-8 -*-

import os
import sys

# Configuración del path para importar correctamente las clases
app_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, app_dir)

from odoo.api_client.odoo.sale import Sale
from odoo.api_client.exceptions import OdooApiException

def main():
    """
    Función principal para ejecutar operaciones de la clase Sale.
    """
    # Configuración de las credenciales de la API de Odoo
    api_host = 'https://tu-servidor-odoo.com'  #NOTE: Reemplaza con la URL de tu servidor Odoo
    api_database = 'tu_base_de_datos'  #NOTE: Reemplaza con el nombre de tu base de datos Odoo
    api_user = 'tu_usuario'  #NOTE: Reemplaza con tu usuario Odoo
    api_password = 'tu_contraseña'  #NOTE: Reemplaza con tu contraseña Odoo

    # Crear una instancia de la clase Sale
    sale_instance = Sale(api_host, api_database, api_user, api_password)

    # ID de la venta que queremos obtener
    sale_id = 10  #NOTE: Reemplaza con un ID de venta real

    # Caso 1: Obtener los detalles de una venta
    try:
        sale_details = sale_instance.get_sale(sale_id)
        print("Detalles de la Venta (ID: {}):".format(sale_id))
        print(sale_details)
    except OdooApiException as e:
        print("Error al obtener detalles de la venta:", e)
    print()

    # Caso 2: Obtener cantidad de ventas
    sale_status = 'done'
    try:
        sale_count = sale_instance.search_count_sale([['state', '=', sale_status]])
        print("Cantidad de ventas con estado {}:".format(sale_status))
        print(sale_count)
    except OdooApiException as e:
        print("Error al obtener la cantidad de ventas:", e)

if __name__ == '__main__':
    main()
