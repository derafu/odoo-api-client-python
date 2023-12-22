#!/usr/bin/python3
# -*- coding: utf-8 -*-

class OdooApiException(Exception):
    """
    Excepción personalizada para manejar errores específicos relacionados con la API de Odoo.

    Esta clase extiende de la clase Exception estándar de Python, proporcionando
    un mecanismo para reportar errores relacionados con las operaciones de la API de Odoo.

    Atributos:
        message (str): Mensaje descriptivo del error.
        code (int, opcional): Código numérico asociado con el error.
        params (dict, opcional): Parámetros o datos adicionales relacionados con el error.
    """

    def __init__(self, message: str, code: int = None, params: dict = None):
        """
        Inicializa la excepción con un mensaje, código y parámetros opcionales.

        Args:
            message (str): Mensaje descriptivo del error.
            code (int, opcional): Código numérico asociado con el error.
            params (dict, opcional): Parámetros o datos adicionales relacionados con el error.
        """
        self.message = message
        self.code = code
        self.params = params
        super().__init__(message, code, params)

    def __str__(self):
        """
        Representación en cadena de la excepción.

        Returns:
            str: Representación en cadena de la excepción que incluye el mensaje de error.
        """
        if self.code is not None:
            return f'{self.message} (Código de error: {self.code})'
        return self.message
