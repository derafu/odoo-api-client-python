#
# Odoo: Cliente de API en Python.
# Copyright (C) Dinn Odoo <https://www.dinnodoo.com>
#

from ... import ApiBase
from ... import ApiException
from .helpdesk_team import HelpdeskTeam
from ..res.partner import ResPartner
from ..mail.alias import MailAlias
from ..mail.followers import MailFollowers
from ..ir.attachment import IrAttachment

class HelpdeskTicket(ApiBase):
    """
    Clase para interactuar con los tickets de soporte técnico (Helpdesk Tickets) en Odoo a través de la API.

    Esta clase extiende `ApiBase`, proporcionando funcionalidades específicas para el manejo del modelo `helpdesk.ticket` en Odoo.
    Permite crear y gestionar tickets de soporte técnico, manejar adjuntos y asociarlos con clientes, equipos de soporte y otros elementos relevantes.

    Las propiedades `res_partner`, `helpdesk_team`, `mail_alias`, y `ir_attachment` permiten acceder
    a instancias relacionadas con clientes, equipos de soporte, alias de correo y adjuntos, respectivamente.

    Adicionalmente, la propiedad `mail_followers` facilita la gestión de seguidores para los tickets, permitiendo agregar o remover seguidores según sea necesario.

    :param str api_host: Host de la API. Se obtiene de la clase base.
    :param str api_database: Base de datos de la API. Se obtiene de la clase base.
    :param str api_user: Usuario de la API. Se obtiene de la clase base.
    :param str api_password: Contraseña de la API. Se obtiene de la clase base.
    """

    model = 'helpdesk.ticket'

    @property
    def res_partner(self):
        if not hasattr(self, '_res_partner'):
            self._res_partner = ResPartner(self.client.api_host, self.client.api_database, self.client.api_user, self.client.api_password)
        return self._res_partner

    @property
    def helpdesk_team(self):
        if not hasattr(self, '_helpdesk_team'):
            self._helpdesk_team = HelpdeskTeam(self.client.api_host, self.client.api_database, self.client.api_user, self.client.api_password)
        return self._helpdesk_team

    @property
    def mail_alias(self):
        if not hasattr(self, '_mail_alias'):
            self._mail_alias = MailAlias(self.client.api_host, self.client.api_database, self.client.api_user, self.client.api_password)
        return self._mail_alias

    @property
    def ir_attachment(self):
        if not hasattr(self, '_ir_attachment'):
            self._ir_attachment = IrAttachment(self.client.api_host, self.client.api_database, self.client.api_user, self.client.api_password)
        return self._ir_attachment

    @property
    def mail_followers(self):
        if not hasattr(self, '_mail_followers'):
            self._mail_followers = MailFollowers(self.client.api_host, self.client.api_database, self.client.api_user, self.client.api_password)
        return self._mail_followers

    def create_ticket(self, partner_name, partner_email, topic, subject, message, team_id, email_api_user, attachments = [], extra_data = None):
        """
        Crea un nuevo ticket de soporte técnico en Odoo.

        :param str partner_name: Nombre del cliente asociado al ticket.
        :param str partner_email: Correo electrónico del cliente.
        :param str topic: Tema o categoría del ticket.
        :param str subject: Asunto del ticket.
        :param str message: Mensaje o descripción detallada del ticket.
        :param str team_email: Correo electrónico del equipo de soporte técnico.
        :param list attachments: Lista de adjuntos para el ticket (opcional).
        :param dict extra_data: Datos adicionales para el ticket (opcional).
        :return: Diccionario con la información del ticket creado.
        :raises ApiException: Si no se puede recuperar la información del equipo o al crear el ticket.
        """
        extra_data = extra_data or {}
        # crear o obtener partner
        partner_id = self._get_or_create_partner(partner_name, partner_email)
        # obtener información del equipo
        team = self.helpdesk_team.search(domains = [['id', '=', team_id]])
        if not team:
            raise ApiException('No es posible recuperar la información del equipo. Valide que el equipo del ID %(team_id)s exista.' % {'team_id': team_id})
        # armar estructura con los datos a enviar del ticket
        ticket_data = {
            'name': f'[{topic}] - {subject}',
            'description': message,
            'team_id': team[0],
            'partner_id': partner_id,
            **extra_data
        }
        ticket_id = self.create(action_data = [ticket_data])
        for attachment in attachments:
            file = {
                'name': attachment['file_name'],
                'type': 'binary',
                'datas': attachment['file_content'].decode(),
                'res_model': self.model,
                'res_id': ticket_id
            }
            self.ir_attachment.create(action_data = [file])
        # obtener el ticket creado
        ticket = self.read(domains = [ticket_id])
        if not ticket:
            raise ApiException('Error al leer el ticket creado con ID %(ticket_id)s' % {'ticket_id': ticket_id})
        # remover seguidores del ticket
        partner_followers = self.res_partner.search(domains = [['email', '=', email_api_user]])
        self.mail_followers.remove_follower_from_record(self.model, ticket_id, partner_followers[0])
        # retonar la información del ticket
        return ticket[0]

    def _get_or_create_partner(self, partner_name, partner_email):
        """
        Obtiene o crea un nuevo cliente (partner) en Odoo.

        :param str partner_name: Nombre del cliente.
        :param str partner_email: Correo electrónico del cliente.
        :return: ID del cliente en Odoo.
        """
        # normalizar correo
        partner_email = str(partner_email).lower()
        # obtener información del partner
        domains_partner = [['email', '=', partner_email]]
        partner = self.res_partner.search(domains = domains_partner)
        if partner:
            return partner[0]
        # si no existe se crea el parnet
        partner_data = {
            'name': partner_name,
            'type': 'contact',
            'company_type': 'person',
            'email': partner_email,
        }
        return self.res_partner.create(action_data = [partner_data])
