#!/usr/bin/python3
# -*- coding: utf-8 -*-

from ...base import OdooApiBase


class AccountMoveLine(OdooApiBase):
    """
    Clase para gestionar las operaciones de facturación en la API de Odoo.

    Esta clase se especializa en el manejo de líneas de movimiento de cuentas (facturas) y permite interactuar
    con modelos relacionados como socios (clientes/proveedores) y compañías en Odoo. Hereda de `OdooApiBase`,
    lo que le permite utilizar todos los métodos definidos en la clase base para realizar operaciones CRUD
    en el modelo `account.move.line`.

    Atributos heredados:
        api_client (ApiClientOdoo): Cliente de la API de Odoo.
        _model (str): Modelo de Odoo sobre el cual opera la instancia (`account.move.line` en este caso).

    Métodos heredados:
        search, search_read, search_count, read, create, write, unlink
    """

    def __init__(self, api_host: str, api_database: str, api_user: str, api_password: str):
        """
        Inicializa la clase `AccountMoveLine` estableciendo la conexión con la API de Odoo y definiendo el modelo
        específico con el que esta clase trabajará.

        Args:
            api_host (str): Host de la API de Odoo.
            api_database (str): Nombre de la base de datos de Odoo.
            api_user (str): Usuario de la API de Odoo.
            api_password (str): Contraseña del usuario de la API.

        Ejemplo:
            account_move_line_api = AccountMoveLine('https://miinstancia.odoo.com', 'mi_base_de_datos', 'mi_usuario', 'mi_contraseña')
        """
        super().__init__(api_host, api_database, api_user, api_password)
        self._model = 'account.move.line'
