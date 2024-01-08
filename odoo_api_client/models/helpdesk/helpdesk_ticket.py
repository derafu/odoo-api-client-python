#!/usr/bin/python3
# -*- coding: utf-8 -*-

from ...base import OdooApiBase

from .helpdesk_team import HelpdeskTeam
from ..res.partner import ResPartner
from ..mail.alias import MailAlias
from ..ir.attachment import IrAttachment

from ...exceptions import OdooApiException


class HelpdeskTicket(OdooApiBase):
    """
    Clase para manejar operaciones con tickets de ayuda (HelpdeskTicket) en la API de Odoo.

    Esta clase permite crear y gestionar tickets de ayuda en Odoo, interactuando con el modelo 'helpdesk.ticket'.
    También maneja entidades relacionadas como socios (partners) y equipos de helpdesk.

    Atributos:
        res_partner (ResPartner): Instancia de ResPartner para interactuar con el modelo de socios.
        helpdesk_team (HelpdeskTeam): Instancia de HelpdeskTeam para gestionar equipos de helpdesk.
        mail_alias (MailAlias): Instancia de MailAlias para manejar alias de correo electrónico.
        ir_attachment (IrAttachment): Instancia de IrAttachment para adjuntar archivos a tickets.

    Métodos heredados:
        search, search_read, search_count, read, create, write, unlink
    """

    def __init__(self, api_host: str, api_database: str, api_user: str, api_password: str):
        """
        Inicializa la clase HelpdeskTicket y sus dependencias.

        Args:
            api_host (str): Host de la API de Odoo.
            api_database (str): Nombre de la base de datos de Odoo.
            api_user (str): Usuario de la API de Odoo.
            api_password (str): Contraseña del usuario de la API.
        """
        super().__init__(api_host, api_database, api_user, api_password)
        self.model = 'helpdesk.ticket'
        self.res_partner = ResPartner(self.api_host, self.api_database, self.api_user, self.api_password)
        self.helpdesk_team = HelpdeskTeam(self.api_host, self.api_database, self.api_user, self.api_password)
        self.mail_alias = MailAlias(self.api_host, self.api_database, self.api_user, self.api_password)
        self.ir_attachment = IrAttachment(self.api_host, self.api_database, self.api_user, self.api_password)

    def create_ticket(self, partner_name, partner_email, topic, subject, message, team_email, attachments = [], extra_data = None):
        """
        Crea un nuevo ticket de ayuda en el modelo 'helpdesk.ticket' en Odoo.

        Args:
            partner_name (str): Nombre del socio o cliente asociado al ticket.
            partner_email (str): Correo electrónico del socio o cliente.
            topic (str): Tópico o categoría del ticket.
            subject (str): Asunto o título breve del ticket.
            message (str): Mensaje detallado o descripción del problema/incidencia.
            team_email (str): Identificador del equipo de helpdesk asignado al ticket.
            attachments (list, opcional): Lista de diccionarios con los datos de los archivos adjuntos.
            extra_data (dict, opcional): Datos adicionales para inicializar el ticket. Por defecto es None.

        Returns:
            dict: Datos del ticket creado, incluyendo su ID y otros campos relevantes.

        Raises:
            ValueError: Si algún argumento requerido está ausente o es inválido.
            OdooApiException: Si ocurre un error en la creación o lectura del ticket en Odoo.
        """

        extra_data = extra_data or {}
        alias_name, alias_domain = team_email.split('@')
        # crear o obtener partner
        partner_id = self._get_or_create_partner(partner_name, partner_email)
        # obtener información del alias en base al alias_name
        alias = self.mail_alias.search(
            domains = [
                ['alias_name','=', alias_name],
                ['alias_domain', '=', alias_domain]
            ]
        )
        if not alias:
            raise OdooApiException('No es posible recuperar la información del equipo. Valide que el alias del email %(team_email)s exista.' % {'team_email': team_email})
        # obtener información del equipo
        team = self.helpdesk_team.search(domains = [['alias_id', '=', alias[0]]])
        if not team:
            raise OdooApiException('No es posible recuperar la información del equipo. Valide que el equipo del email %(team_email)s exista.' % {'team_email': team_email})
        # armar estructura con los datos a enviar del ticket
        ticket_data = {
            'name': f'[{topic}] - {subject}',
            'description': message,
            'team_id': team[0],
            'partner_id': partner_id,
            **extra_data
        }
        ticket_id = self.create(action_data = [ticket_data])
        # obtener el ticket creado
        ticket = self.read(domains = [ticket_id])
        if not ticket:
            raise OdooApiException('Error al leer el ticket creado con ID %(ticket_id)s' % {'ticket_id': ticket_id})
        for attachment in attachments:
            file = {
                'name': attachment['file_name'],
                'type': 'binary',
                'datas': attachment['file_content'].decode(),
                'res_model': self.model,
                'res_id': ticket_id
            }
            self.ir_attachment.create(action_data = [file])
        # retonar la información del ticket
        return ticket[0]

    def _get_or_create_partner(self, partner_name, partner_email):
        """
        Obtiene el ID de un partner (socio) existente en Odoo basado en su email, o crea uno nuevo si no existe.

        Args:
            partner_name (str): Nombre del partner.
            partner_email (str): Email del partner.

        Returns:
            int: ID del partner en Odoo, ya sea encontrado o recién creado.

        Nota:
            Este es un método auxiliar privado utilizado dentro de create_ticket para abstraer y optimizar
            la gestión de partners en el contexto de creación de tickets.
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
