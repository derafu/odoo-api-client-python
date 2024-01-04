#!/usr/bin/python3
# -*- coding: utf-8 -*-

from ...exceptions import OdooApiException
from ...base import OdooApiBase

from ..res.partner import Partner
from .helpdesk_team import HelpdeskTeam
from ..mail.alias import MailAlias
from ..ir.attachment import IrAttachment
class HelpdeskTicket(OdooApiBase):
    """
    Clase para manejar las operaciones de tickets de ayuda (HelpdeskTicket) en la API de Odoo.
    Hereda de OdooApiBase y utiliza métodos específicos para trabajar con el modelo 'helpdesk.ticket'.
    """

    _model = 'helpdesk.ticket'

    def __init__(self, api_host: str, api_database: str, api_user: str, api_password: str):
        """
        Inicializa la clase HelpdeskTicket, creando instancias de Partner.
        """
        super().__init__(api_host, api_database, api_user, api_password)
        self.partner = Partner(self.api_host, self.api_database, self.api_user, self.api_password)
        self.helpdesk_team = HelpdeskTeam(self.api_host, self.api_database, self.api_user, self.api_password)
        self.mail_alias = MailAlias(self.api_host, self.api_database, self.api_user, self.api_password)
        self.ir_attachment = IrAttachment(self.api_host, self.api_database, self.api_user, self.api_password)

    def search(self, domains, action_data = {}):
        """
        Busca registros en el modelo 'helpdesk.ticket' basado en un filtro de dominio.

        Args:
            domains (list): Lista de criterios de filtro.
            action_data (dict): Datos adicionales para la acción.

        Returns:
            list: Identificadores de base de datos de registros que coinciden con el filtro.
        """
        return self.api_client.client_execute_kw(self._model, 'search', domains, action_data)

    def search_read(self, domains, action_data = {}):
        """
        Realiza una búsqueda seguida de una lectura en el modelo 'helpdesk.ticket'.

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

    def create(self, domains):
        """
        Crea un nuevo registro en el modelo 'helpdesk.ticket'.

        Args:
            domains (dict): Diccionario con los datos del ticket a crear.
        Returns:
            int: ID del registro creado.
        """
        return self.api_client.client_execute_kw(self._model, 'create', domains)

    def write(self, domains, action_data):
        """
        Actualiza uno o más registros en el modelo 'helpdesk.ticket'.

        Args:
            domains (list): IDs de los registros a actualizar.
            action_data (dict): Campos y valores a actualizar.

        Returns:
            bool: Verdadero si la operación fue exitosa.
        """
        return self.api_client.client_execute_kw(self._model, 'write', domains, action_data)

    def unlink(self, domains, action_data = {}):
        """
        Elimina registros en el modelo 'helpdesk.ticket'.

        Args:
            domains (list): IDs de los registros a eliminar.
            action_data (dict): Datos adicionales para la acción.

        Returns:
            bool: Verdadero si la operación fue exitosa.
        """
        return self.api_client.client_execute_kw(self._model, 'unlink', domains, action_data)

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
             [
                ['alias_name','=', alias_name],
                ['alias_domain', '=', alias_domain]
            ]
        )
        if not alias:
            raise OdooApiException('No es posible recuperar la información del equipo. Valide que el alias del email %(team_email)s exista.' % {'team_email': team_email})
        # obtener información del equipo
        team = self.helpdesk_team.search([['alias_id', '=', alias[0]]])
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
        ticket_id = self.create(ticket_data)
        # obtener el ticket creado
        ticket = self.read([ticket_id])
        if not ticket:
            raise OdooApiException('Error al leer el ticket creado con ID %(ticket_id)s' % {'ticket_id': ticket_id})
        for attachment in attachments:
            file = {
                'name': attachment['file_name'],
                'type': 'binary',
                'datas': attachment['file_content'].decode(),
                'res_model': self._model,
                'res_id': ticket_id
            }
            self.ir_attachment.create(file)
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
        partner = self.partner.search(domains_partner)
        if partner:
            return partner[0]
        # si no existe se crea el parnet
        partner_data = {
            'name': partner_name,
            'type': 'contact',
            'company_type': 'person',
            'email': partner_email,
        }
        return self.partner.create(partner_data)