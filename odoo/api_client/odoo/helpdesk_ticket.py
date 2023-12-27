#!/usr/bin/python3
# -*- coding: utf-8 -*-

from ..exceptions import OdooApiException
from ..base import OdooApiBase

from .helpdesk_team import HelpdeskTeam
from .partner import Partner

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

    def create_ticket(self, partner_name, partner_email, topic, subject, message, team_id, extra_data = {}):
        """
        Crea un nuevo ticket de ayuda en el modelo 'helpdesk.ticket'.

        Args:
            partner_name (str): Nombre del socio.
            partner_email (str): Email del socio.
            topic (str): Tópico del ticket.
            subject (str): Asunto del ticket.
            message (str): Mensaje o descripción del ticket.
            team_id (int): ID del equipo de ayuda.
            extra_data (dict, opcional): Datos adicionales para inicializar el ticket.

        Returns:
            dict: Datos del ticket creado.
        """
        data = {
            'partner_name': partner_name,
            'partner_email': partner_email,
            'name': f'[{topic}] - {subject}',
            'description': message,
            'team_id': team_id,
            **extra_data}

        # Obtener datos del partner
        domains_ticket_partner = [['email', '=', partner_email]]
        partner = self.partner.search_read(domains_ticket_partner)
        if partner:
            data['partner_id'] = partner[0]['id']
        else:
            partner = {
                'name': partner_name,
                'type': 'contact',
                'company_type': 'person',
                'email': partner_email,
            }
            data['partner_id'] = self.partner.create(partner)

        # Crear ticket
        ticket_id = self.create(data)
        if not ticket_id:
            raise OdooApiException('Error al crear el ticket')

        # Obtener información del ticket creado
        ticket = self.read([ticket_id])
        if not ticket:
            raise OdooApiException('Error al leer el ticket creado')

        return ticket[0]
