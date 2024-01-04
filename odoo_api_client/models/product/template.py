#!/usr/bin/python3
# -*- coding: utf-8 -*-

from ...base import OdooApiBase


class ProductTemplate(OdooApiBase):
    """
    Hereda de OdooApiBase y utiliza métodos específicos para trabajar con el modelo 'product.template'.
    """

    def __init__(self, api_host: str, api_database: str, api_user: str, api_password: str):
        """
        Inicializa la clase ProductTemplate,
        """
        super().__init__(api_host, api_database, api_user, api_password)
        self._model = 'product.template'
