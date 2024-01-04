#!/usr/bin/python3
# -*- coding: utf-8 -*-

from ...base import OdooApiBase


class ResCompany(OdooApiBase):
    """
    Clase para manejar las operaciones de socios (ResCompany) en la API de Odoo.
    Hereda de OdooApiBase y utiliza métodos específicos para trabajar con el modelo 'res.company'.
    """

    def __init__(self, api_host: str, api_database: str, api_user: str, api_password: str):
        """
        Inicializa la clase ResCompany,
        """
        super().__init__(api_host, api_database, api_user, api_password)
        self._model = 'res.company'
