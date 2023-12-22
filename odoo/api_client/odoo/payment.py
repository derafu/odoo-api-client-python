#!/usr/bin/python3
# -*- coding: utf-8 -*-

from ..base import OdooApiBase

class Payment(OdooApiBase):
    """
    Clase para manejar las operaciones de pagos (Payment) en la API de Odoo.
    Hereda de OdooApiBase y utiliza métodos específicos para trabajar con el modelo 'account.payment'.
    """

    _model = 'account.payment'

    def search(self, domains, action_data = {}):
        """
        Busca registros en el modelo 'account.payment' basado en un filtro de dominio.

        Args:
            domains (list): Lista de criterios de filtro.
            action_data (dict): Datos adicionales para la acción.

        Returns:
            list: Identificadores de base de datos de registros que coinciden con el filtro.
        """
        return self.api_client.client_execute_kw(self._model, 'search', domains, action_data)

    def search_read(self, domains, action_data = {}):
        """
        Realiza una búsqueda seguida de una lectura en el modelo 'account.payment'.

        Args:
            domains (list): Lista de criterios de filtro.
            action_data (dict): Campos específicos para recuperar.

        Returns:
            list: Datos de los registros que coinciden con el filtro.
        """
        return self.api_client.client_execute_kw(self._model, 'search_read', domains, action_data)

    def search_count(self, domains, action_data = {}):
        """
        Cuenta el número de registros que coinciden con el filtro de búsqueda.

        Args:
            domains (list): Lista de criterios de filtro.
            action_data (dict): Datos adicionales para la acción.

        Returns:
            int: Número de registros que coinciden con el filtro.
        """
        return self.api_client.client_execute_kw(self._model, 'search_count', domains, action_data)

    def read(self, domains, action_data = {}):
        """
        Obtiene los datos de registros específicos por ID.

        Args:
            domains (list): Lista de IDs de los registros.
            action_data (dict): Campos específicos para recuperar.

        Returns:
            list: Datos de los registros especificados.
        """
        return self.api_client.client_execute_kw(self._model, 'read', domains, action_data)

    def create(self, domains, action_data):
        """
        Crea un nuevo registro en el modelo 'account.payment'.

        Args:
            domains (list): No se utiliza en este método, pero se mantiene por consistencia.
            action_data (dict): Datos para inicializar el registro.

        Returns:
            int: ID del registro creado.
        """
        return self.api_client.client_execute_kw(self._model, 'create', domains, action_data)

    def write(self, domains, action_data):
        """
        Actualiza uno o más registros en el modelo 'account.payment'.

        Args:
            domains (list): IDs de los registros a actualizar.
            action_data (dict): Campos y valores a actualizar.

        Returns:
            bool: Verdadero si la operación fue exitosa.
        """
        return self.api_client.client_execute_kw(self._model, 'write', domains, action_data)

    def unlink(self, domains, action_data = {}):
        """
        Elimina registros en el modelo 'account.payment'.

        Args:
            domains (list): IDs de los registros a eliminar.
            action_data (dict): Datos adicionales para la acción.

        Returns:
            bool: Verdadero si la operación fue exitosa.
        """
        return self.api_client.client_execute_kw(self._model, 'unlink', domains, action_data)
