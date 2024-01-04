#!/usr/bin/python3
# -*- coding: utf-8 -*-


import os
import sys

# Configuración del path para importar correctamente las clases
app_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, app_dir)

from odoo_api_client.models.sale.order import SaleOrder
from odoo_api_client.exceptions import OdooApiException


def main(sale_id, sale_status):
    """
    Función principal para ejecutar operaciones de la clase SaleOrder.
    """
    # Configuración de las credenciales de la API de Odoo
    api_host = os.getenv('ODOO_API_HOST')
    api_database = os.getenv('ODOO_API_DATABASE')
    api_user = os.getenv('ODOO_API_USER')
    api_password = os.getenv('ODOO_API_PASSWORD')

    # Crear una instancia de la clase SalSaleOrdere
    sale_instance = SaleOrder(api_host, api_database, api_user, api_password)

    # Caso 1: Obtener los detalles de una venta
    try:
        sale_details = sale_instance.get_sale_order(sale_id)
        print("Detalles de la Venta (ID: {id}):".format(id=sale_id))
        print(sale_details)
    except OdooApiException as e:
        print("Error al obtener detalles de la venta:", e)
    print()

    # Caso 2: Obtener cantidad de ventas
    try:
        sale_count = sale_instance.search_count([['state', '=', sale_status]])
        print("Cantidad de ventas con estado {status}:".format(status=sale_status))
        print(sale_count)
    except OdooApiException as e:
        print("Error al obtener la cantidad de ventas:", e)

if __name__ == '__main__':
    # NOTE: Ajustar los valores según sea necesario
    main(
        sale_id = 10,           # ID de venta real
        sale_status = 'done'    # Estado de ventas
    )
