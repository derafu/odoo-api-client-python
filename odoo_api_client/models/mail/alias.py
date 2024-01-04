#!/usr/bin/python3
# -*- coding: utf-8 -*-

from ...base import OdooApiBase


class MailAlias(OdooApiBase):
    """
    Hereda de OdooApiBase y utiliza métodos específicos para trabajar con el modelo 'mail.alias'.
    """

    def __init__(self, api_host: str, api_database: str, api_user: str, api_password: str):
        """
        Inicializa la clase MailAlias,
        """
        super().__init__(api_host, api_database, api_user, api_password)
        self._model = 'mail.alias'
