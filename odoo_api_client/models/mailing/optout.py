#
# Odoo: Cliente de API en Python.
# Copyright (C) Dinn Odoo <https://www.dinnodoo.com>
#

"""Módulo para gestionar motivos de exclusión de mailing."""

from ... import ApiBase, OdooRecord


class MailingSubscriptionOptout(ApiBase):

    """
    Clase para gestionar motivos de exclusión de mailing.

    Esta clase extiende `ApiBase`, proporcionando funcionalidades
    específicas para interactuar con el modelo
    `mailing.subscription.optout` en Odoo. Permite obtener los
    motivos de exclusión disponibles cuando los usuarios se dan de
    baja de listas de correo.

    Los motivos de exclusión típicamente incluyen opciones como "Ya
    no me interesa", "Recibo demasiados correos", "Otro", etc.

    :param str api_host: Host de la API. Se obtiene de la clase base.
    :param str api_database: Base de datos de la API. Se obtiene de
        la clase base.
    :param str api_user: Usuario de la API. Se obtiene de la clase
        base.
    :param str api_password: Contraseña de la API. Se obtiene de la
        clase base.
    """

    model = 'mailing.subscription.optout'

    def get_all_reasons(self) -> list[OdooRecord]:
        """
        Obtiene todos los motivos de exclusión disponibles.

        :return: Lista de diccionarios con la información de cada
            motivo. Cada diccionario contiene: 'id', 'name'.
        :rtype: list[OdooRecord]
        """
        # Usar búsqueda de IDs mayores a 0 para obtener todos.
        reasons = self.search_read(
            [['id', '>', 0]],
            action_data={'fields': ['id', 'name'], 'order': 'sequence, id'},
        )
        return reasons

    def find_by_name(self, name: str) -> list[OdooRecord]:
        """
        Busca un motivo de exclusión por su nombre.

        :param str name: Nombre del motivo a buscar (puede ser parcial,
            no es case-sensitive).
        :return: Lista de motivos que coinciden con el nombre buscado.
        :rtype: list[OdooRecord]
        """
        reasons = self.search_read(
            [['name', 'ilike', name]], action_data={'fields': ['id', 'name']}
        )
        return reasons
