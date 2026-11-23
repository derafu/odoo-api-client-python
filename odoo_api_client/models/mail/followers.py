#
# Odoo: Cliente de API en Python.
# Copyright (C) Dinn Odoo <https://www.dinnodoo.com>
#

"""Módulo para gestión de seguidores en Odoo."""

from collections.abc import Sequence

from ... import ApiBase, OdooParam, OdooRecord, many2one_id, record_id
from ..res.partner import ResPartner
from ..res.user import ResUser


class MailFollowers(ApiBase):

    """
    Clase para gestionar seguidores (followers) en Odoo.

    Esta clase extiende `ApiBase`, proporcionando funcionalidades
    específicas para interactuar con el modelo `mail.followers` en
    Odoo. Permite agregar y remover seguidores de diversos modelos
    como tickets de Helpdesk, registros de clientes y otros.

    La clase facilita la administración de la participación y
    seguimiento en distintos registros de Odoo, permitiendo una
    gestión detallada de quién recibe notificaciones y
    actualizaciones.

    :param str api_host: Host de la API. Se obtiene de la clase
        base.
    :param str api_database: Base de datos de la API. Se obtiene de
        la clase base.
    :param str api_user: Usuario de la API. Se obtiene de la clase
        base.
    :param str api_password: Contraseña de la API. Se obtiene de la
        clase base.
    """

    model = 'mail.followers'

    @property
    def res_user(self) -> ResUser:
        """Instancia de ResUser con la misma conexión."""
        if not hasattr(self, '_res_user'):
            self._res_user = ResUser(
                self.client.api_host,
                self.client.api_database,
                self.client.api_user,
                self.client.api_password,
            )
        return self._res_user

    @property
    def res_partner(self) -> ResPartner:
        """Instancia de ResPartner con la misma conexión."""
        if not hasattr(self, '_res_partner'):
            self._res_partner = ResPartner(
                self.client.api_host,
                self.client.api_database,
                self.client.api_user,
                self.client.api_password,
            )
        return self._res_partner

    def remove_follower_from_record(
        self, res_model: str, res_id: int, partner_id: int
    ) -> bool:
        """
        Remueve un seguidor de un registro específico en Odoo.

        Este método busca y elimina un seguidor basado en el modelo,
        ID del registro y ID del partner.

        :param str res_model: Modelo del registro al cual está
            asociado el seguidor.
        :param int res_id: ID del registro del cual se va a remover
            el seguidor.
        :param int partner_id: ID del seguidor (partner) a remover.
        :return: True si el seguidor fue removido con éxito, False de
            lo contrario.
        :rtype: bool
        """
        follower_record = self.search(
            domains=[
                ['res_model', '=', res_model],
                ['res_id', '=', res_id],
                ['partner_id', '=', partner_id],
            ]
        )
        # Si se encontró el seguidor, eliminarlo
        if follower_record:
            self.unlink(domains=follower_record)
            return True
        return False

    def add_follower_to_record(
        self, res_model: str, res_id: int, partner_id: int
    ) -> list[OdooRecord]:
        """
        Agrega un seguidor a un registro específico en Odoo.

        Este método crea un nuevo registro de seguidor asociándolo con
        un modelo específico y un ID de registro, basado en el ID del
        partner.

        :param str res_model: Modelo del registro al cual se va a
            asociar el seguidor.
        :param int res_id: ID del registro al cual se va a agregar el
            seguidor.
        :param int partner_id: ID del seguidor (partner) a agregar.
        :return: Información del registro del seguidor creado.
        :rtype: list[OdooRecord]
        """
        # Crear el seguidor para el modelo y registro especificados
        follower_data: dict[str, OdooParam] = {
            'res_model': res_model,
            'res_id': res_id,
            'partner_id': partner_id,
        }
        follower_record_id = self.create(action_data=[follower_data])
        return self.read(domains=[follower_record_id])

    def remove_follower_by_user_id(
        self, res_model: str, res_id: int, users_id: Sequence[int]
    ) -> list[OdooRecord]:
        """
        Remueve un seguidor de un registro específico en Odoo.

        Este método busca y elimina un seguidor basado en el modelo,
        ID del registro y ID del usuario. Los usuarios que no existen
        o no tienen partner se omiten.

        :param str res_model: Modelo del registro al cual está
            asociado el seguidor.
        :param int res_id: ID del registro del cual se va a remover
            el seguidor.
        :param list users_id:  Listado de IDs los usuarios a
            eliminar.
        :return: list Listado con los usuarios removidos.
        :rtype: list[OdooRecord]
        """
        users_removed: list[OdooRecord] = []
        for user_id in users_id:
            users = self.res_user.read(
                domains=[user_id],
                action_data={'fields': ['id', 'name', 'partner_id']},
            )
            if not users:
                continue
            user = users[0]
            partner_id = many2one_id(user.get('partner_id'))
            if partner_id is None:
                continue
            removed = self.remove_follower_from_record(
                res_model, res_id, partner_id
            )
            if removed:
                users_removed.append(user)
        return users_removed

    def remove_follower_by_partner_id(
        self, res_model: str, res_id: int, partners_id: Sequence[int]
    ) -> list[OdooRecord]:
        """
        Remueve un seguidor de un registro específico en Odoo.

        Este método busca y elimina un seguidor basado en el modelo,
        ID del registro y ID del partner. Los partners que no existen
        se omiten.

        :param str res_model: Modelo del registro al cual está
            asociado el seguidor.
        :param int res_id: ID del registro del cual se va a remover
            el seguidor.
        :param list partners_id:  Listado de IDs de partner a
            eliminar.
        :return: list Listado con los partners removidos.
        :rtype: list[OdooRecord]
        """
        partner_removed: list[OdooRecord] = []
        for partner_id in partners_id:
            partners = self.res_partner.read(
                domains=[partner_id], action_data={'fields': ['id', 'name']}
            )
            if not partners:
                continue
            partner = partners[0]
            removed = self.remove_follower_from_record(
                res_model, res_id, record_id(partner)
            )
            if removed:
                partner_removed.append(partner)
        return partner_removed
