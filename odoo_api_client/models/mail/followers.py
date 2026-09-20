#
# Odoo: Cliente de API en Python.
# Copyright (C) Dinn Odoo <https://www.dinnodoo.com>
#

"""Módulo para gestión de seguidores en Odoo."""

from ... import ApiBase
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
    def res_user(self):
        if not hasattr(self, '_res_user'):
            self._res_user = ResUser(
                self.client.api_host, self.client.api_database,
                self.client.api_user, self.client.api_password
            )
        return self._res_user

    @property
    def res_partner(self):
        if not hasattr(self, '_res_partner'):
            self._res_partner = ResPartner(
                self.client.api_host, self.client.api_database,
                self.client.api_user, self.client.api_password
            )
        return self._res_partner

    def remove_follower_from_record(self, res_model, res_id, partner_id):
        """
        Remueve un seguidor de un registro específico en Odoo.

        Este método busca y elimina un seguidor basado en el modelo,
        ID del registro y ID del partner.

        :param str res_model: Modelo del registro al cual está
            asociado el seguidor.
        :param int res_id: ID del registro del cual se va a remover
            el seguidor.
        :param int partners_id:  Listado de IDs del seguidor
            (partner) a remover.
        :return: True si el seguidor fue removido con éxito, False de
            lo contrario.
        """
        follower_record = self.search(domains = [
            ['res_model', '=', res_model],
            ['res_id', '=', res_id],
            ['partner_id', '=', partner_id]
        ])
        # Si se encontró el seguidor, eliminarlo
        if follower_record:
            self.unlink(domains = follower_record)
            return True
        return False

    def add_follower_to_record(self, res_model, res_id, partner_id):
        """
        Agrega un seguidor a un registro específico en Odoo.

        Este método crea un nuevo registro de seguidor asociándolo con
        un modelo específico y un ID de registro, basado en el ID del
        partner.

        :param str res_model: Modelo del registro al cual se va a
            asociar el seguidor.
        :param int res_id: ID del registro al cual se va a agregar el
            seguidor.
        :param list partner_id:  Listado de IDs del seguidor (partner)
            a agregar.
        :return: Información del registro del seguidor creado.
        """
        # Crear el seguidor para el modelo y registro especificados
        follower_data = {
            'res_model': res_model,
            'res_id': res_id,
            'partner_id': partner_id
        }
        follower_record_id = self.create(action_data = [follower_data])
        follower_record = self.read(domains = [follower_record_id])
        return follower_record

    def remove_follower_by_user_id(self, res_model, res_id, users_id):
        """
        Remueve un seguidor de un registro específico en Odoo.

        Este método busca y elimina un seguidor basado en el modelo,
        ID del registro y ID del usuario.

        :param str res_model: Modelo del registro al cual está
            asociado el seguidor.
        :param int res_id: ID del registro del cual se va a remover
            el seguidor.
        :param list users_id:  Listado de IDs los usuarios a
            eliminar.
        :return: list Listado con los usuarios removidos.
        """
        users_removed = []
        for user_id in users_id:
            user = self.res_user.read(
                domains = [user_id],
                action_data = {'fields': ['id', 'name', 'partner_id']}
            )
            user = user[0]
            removed = self.remove_follower_from_record(
                res_model, res_id, user['partner_id'][0]
            )
            if removed:
                users_removed.append(user)
        return users_removed

    def remove_follower_by_partner_id(self, res_model, res_id, partners_id):
        """
        Remueve un seguidor de un registro específico en Odoo.

        Este método busca y elimina un seguidor basado en el modelo,
        ID del registro y ID del partner.

        :param str res_model: Modelo del registro al cual está
            asociado el seguidor.
        :param int res_id: ID del registro del cual se va a remover
            el seguidor.
        :param list partners_id:  Listado de IDs de partner a
            eliminar.
        :return: list Listado con los IDs de los usuarios removidos.
        """
        partner_removed = []
        for partner_id in partners_id:
            partner = self.res_partner.read(
                domains = [partner_id],
                action_data = {'fields': ['id', 'name']}
            )
            partner = partner[0]
            removed = self.remove_follower_from_record(
                res_model, res_id, partner['id']
            )
            if removed:
                partner_removed.append(partner)
        return partner_removed

