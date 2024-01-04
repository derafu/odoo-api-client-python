#!/usr/bin/python3
# -*- coding: utf-8 -*-

from ...base import OdooApiBase


class AccountMoveLine(OdooApiBase):
    """
    Clase para gestionar las operaciones de facturación en la API de Odoo.
    Permite manejar facturas así como interactuar con modelos relacionados como socios y compañías.
    """

    def __init__(self, api_host: str, api_database: str, api_user: str, api_password: str):
        """
        Inicializa la clase Account
        """
        super().__init__(api_host, api_database, api_user, api_password)
        self._model = 'account.move.line'
