#!/usr/bin/python3
# -*- coding: utf-8 -*-

from ...base import OdooApiBase


class ResPartner(OdooApiBase):
    """
    Clase para manejar las operaciones de socios (ResPartner) en la API de Odoo.
    Hereda de OdooApiBase y utiliza métodos específicos para trabajar con el modelo 'res.partner'.
    """

    def __init__(self, api_host: str, api_database: str, api_user: str, api_password: str):
        """
        Inicializa la clase ResPartner,
        """
        super().__init__(api_host, api_database, api_user, api_password)
        self._model = 'res.partner'
