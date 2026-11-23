#
# Odoo: Cliente de API en Python.
# Copyright (C) Dinn Odoo <https://www.dinnodoo.com>
#

"""Módulo para gestión de tickets de soporte en Odoo."""

from collections.abc import Sequence
from typing import TypedDict

from ... import ApiBase, ApiException, OdooKwargs, OdooParam, OdooRecord
from ..ir.attachment import IrAttachment
from ..mail.alias import MailAlias
from ..res.partner import ResPartner
from .helpdesk_team import HelpdeskTeam


class TicketAttachment(TypedDict):

    """
    Adjunto de un ticket de soporte.

    :param str file_name: Nombre del archivo.
    :param bytes file_content: Contenido del archivo codificado en
        base64.
    """

    file_name: str
    file_content: bytes


class HelpdeskTicket(ApiBase):

    """
    Clase para interactuar con tickets de soporte técnico en Odoo.

    Esta clase extiende `ApiBase`, proporcionando funcionalidades
    específicas para el manejo del modelo `helpdesk.ticket` en Odoo.
    Permite crear y gestionar tickets de soporte técnico, manejar
    adjuntos y asociarlos con clientes, equipos de soporte y otros
    elementos relevantes.

    Las propiedades `res_partner`, `helpdesk_team`, `mail_alias`, y
    `ir_attachment` permiten acceder a instancias relacionadas con
    clientes, equipos de soporte, alias de correo y adjuntos,
    respectivamente.

    :param str api_host: Host de la API. Se obtiene de la clase
        base.
    :param str api_database: Base de datos de la API. Se obtiene de
        la clase base.
    :param str api_user: Usuario de la API. Se obtiene de la clase
        base.
    :param str api_password: Contraseña de la API. Se obtiene de la
        clase base.
    """

    model = 'helpdesk.ticket'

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

    @property
    def helpdesk_team(self) -> HelpdeskTeam:
        """Instancia de HelpdeskTeam con la misma conexión."""
        if not hasattr(self, '_helpdesk_team'):
            self._helpdesk_team = HelpdeskTeam(
                self.client.api_host,
                self.client.api_database,
                self.client.api_user,
                self.client.api_password,
            )
        return self._helpdesk_team

    @property
    def mail_alias(self) -> MailAlias:
        """Instancia de MailAlias con la misma conexión."""
        if not hasattr(self, '_mail_alias'):
            self._mail_alias = MailAlias(
                self.client.api_host,
                self.client.api_database,
                self.client.api_user,
                self.client.api_password,
            )
        return self._mail_alias

    @property
    def ir_attachment(self) -> IrAttachment:
        """Instancia de IrAttachment con la misma conexión."""
        if not hasattr(self, '_ir_attachment'):
            self._ir_attachment = IrAttachment(
                self.client.api_host,
                self.client.api_database,
                self.client.api_user,
                self.client.api_password,
            )
        return self._ir_attachment

    def create_ticket(
        self,
        partner_name: str,
        partner_email: str,
        topic: int | str,
        subject: str,
        message: str,
        team_id: int,
        attachments: Sequence[TicketAttachment] | None = None,
        extra_data: OdooKwargs | None = None,
    ) -> OdooRecord:
        """
        Crea un nuevo ticket de soporte técnico en Odoo.

        :param str partner_name: Nombre del cliente asociado al
            ticket.
        :param str partner_email: Correo electrónico del cliente.
        :param topic: Tema o categoría del ticket (etiqueta que se usa
            en ``tag_ids`` si ``extra_data`` no la indica).
        :type topic: int or str
        :param str subject: Asunto del ticket.
        :param str message: Mensaje o descripción detallada del
            ticket.
        :param int team_id: ID del equipo de soporte técnico.
        :param list attachments: Lista de adjuntos para el ticket
            (opcional).
        :param dict extra_data: Datos adicionales para el ticket
            (opcional).
        :return: Diccionario con la información del ticket creado.
        :rtype: OdooRecord
        :raises ApiException: Si no se puede recuperar la información
            del equipo o al crear el ticket.
        """
        if attachments is None:
            attachments = []
        if extra_data is None:
            extra_data = {}
        # crear o obtener partner
        partner_id = self._get_or_create_partner(partner_name, partner_email)
        # obtener información del equipo
        team = self.helpdesk_team.search(domains=[['id', '=', team_id]])
        if not team:
            raise ApiException(
                'No es posible recuperar la información del equipo. '
                f'Valide que el equipo del ID {team_id} exista.'
            )
        # armar estructura con los datos a enviar del ticket
        ticket_data: dict[str, OdooParam] = {
            'name': subject,
            'description': message,
            'team_id': team[0],
            'partner_id': partner_id,
            **extra_data,
        }
        if 'tag_ids' not in ticket_data:
            ticket_data['tag_ids'] = [topic]
        ticket_id = self.create(action_data=[ticket_data])
        for attachment in attachments:
            file: dict[str, OdooParam] = {
                'name': attachment['file_name'],
                'type': 'binary',
                'datas': attachment['file_content'].decode(),
                'res_model': self.model,
                'res_id': ticket_id,
            }
            self.ir_attachment.create(action_data=[file])
        # obtener el ticket creado
        ticket = self.read(domains=[ticket_id])
        if not ticket:
            raise ApiException(
                f'Error al leer el ticket creado con ID {ticket_id}'
            )
        # retonar la información del ticket
        return ticket[0]

    def _get_or_create_partner(
        self, partner_name: str, partner_email: str
    ) -> int:
        """
        Obtiene o crea un nuevo cliente (partner) en Odoo.

        :param str partner_name: Nombre del cliente.
        :param str partner_email: Correo electrónico del cliente.
        :return: ID del cliente en Odoo.
        :rtype: int
        """
        # normalizar correo
        partner_email = str(partner_email).lower()
        # obtener información del partner
        domains_partner = [['email', '=', partner_email]]
        partner = self.res_partner.search(domains=domains_partner)
        if partner:
            return partner[0]
        # si no existe se crea el parnet
        partner_data = {
            'name': partner_name,
            'type': 'contact',
            'company_type': 'person',
            'email': partner_email,
        }
        return self.res_partner.create(action_data=[partner_data])
