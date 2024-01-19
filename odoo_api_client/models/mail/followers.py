#
# Odoo: Cliente de API en Python.
# Copyright (C) Dinn Odoo <https://www.dinnodoo.com>
#

from ... import ApiBase

class MailFollowers(ApiBase):
    """
    Clase para gestionar los seguidores (followers) en Odoo a través de la API.

    Esta clase extiende `ApiBase`, proporcionando funcionalidades específicas para interactuar con el modelo `mail.followers` en Odoo.
    Permite agregar y remover seguidores de diversos modelos como tickets de Helpdesk, registros de clientes y otros.

    La clase facilita la administración de la participación y seguimiento en distintos registros de Odoo,
      permitiendo una gestión detallada de quién recibe notificaciones y actualizaciones.

    :param str api_host: Host de la API. Se obtiene de la clase base.
    :param str api_database: Base de datos de la API. Se obtiene de la clase base.
    :param str api_user: Usuario de la API. Se obtiene de la clase base.
    :param str api_password: Contraseña de la API. Se obtiene de la clase base.
    """

    model = 'mail.followers'

    def remove_follower_from_record(self, res_model, res_id, partner_id):
        """
        Remueve un seguidor de un registro específico en Odoo.

        Este método busca y elimina un seguidor basado en el modelo, ID del registro y ID del partner.

        :param str res_model: Modelo del registro al cual está asociado el seguidor.
        :param int res_id: ID del registro del cual se va a remover el seguidor.
        :param int partner_id: ID del seguidor (partner) a remover.
        :return: True si el seguidor fue removido con éxito, False de lo contrario.
        """
        follower_record = self.search([
            [
                ['res_model', '=', res_model],
                ['res_id', '=', res_id],
                ['partner_id', '=', partner_id]
            ]
        ])
        # Si se encontró el seguidor, eliminarlo
        if follower_record:
            self.unlink([follower_record])
            return True
        else:
            return False

    def add_follower_to_record(self, res_model, res_id, partner_id):
        """
        Agrega un seguidor a un registro específico en Odoo.

        Este método crea un nuevo registro de seguidor asociándolo con un modelo específico y un ID de registro, basado en el ID del partner.

        :param str res_model: Modelo del registro al cual se va a asociar el seguidor.
        :param int res_id: ID del registro al cual se va a agregar el seguidor.
        :param int partner_id: ID del seguidor (partner) a agregar.
        :return: Información del registro del seguidor creado.
        """
        # Crear el registro del seguidor en 'mail.followers' para el modelo y registro especificados
        follower_data = {
            'res_model': res_model,
            'res_id': res_id,
            'partner_id': partner_id
        }
        follower_record_id = self.create(action_data = [follower_data])
        follower_record = self.read(domains = [follower_record_id])
        return follower_record