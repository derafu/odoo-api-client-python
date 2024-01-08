#!/usr/bin/python3
# -*- coding: utf-8 -*-

from ....base import OdooApiBase


class L10nClAccountInoiceReference(OdooApiBase):

    def __init__(self, api_host: str, api_database: str, api_user: str, api_password: str):
        """
        Inicializa la clase `L10nClAccountInoiceReference`, estableciendo la conexión con la API de Odoo y definiendo
        el modelo específico 'l10n_cl.account.invoice.reference' con el que trabajará.

        Args:
            api_host (str): Host de la API de Odoo.
            api_database (str): Nombre de la base de datos de Odoo.
            api_user (str): Usuario de la API de Odoo.
            api_password (str): Contraseña del usuario de la API.
        """
        super().__init__(api_host, api_database, api_user, api_password)
        self._model = 'l10n_cl.account.invoice.reference'
