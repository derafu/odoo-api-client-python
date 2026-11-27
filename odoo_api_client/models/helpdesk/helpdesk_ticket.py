"""Module for managing helpdesk tickets in Odoo."""

from collections.abc import Sequence
from typing import TypedDict

from ... import ApiBase, OdooApiError, OdooKwargs, OdooParam, OdooRecord
from ..ir.attachment import IrAttachment
from ..mail.alias import MailAlias
from ..res.partner import ResPartner
from .helpdesk_team import HelpdeskTeam


class TicketAttachment(TypedDict):

    """
    Attachment of a helpdesk ticket.

    :param str file_name: File name.
    :param bytes file_content: Base64-encoded file content.
    """

    file_name: str
    file_content: bytes


class HelpdeskTicket(ApiBase):

    """
    Client for helpdesk tickets in Odoo.

    This class extends `ApiBase`, providing functionality specific to
    the `helpdesk.ticket` model in Odoo. It allows creating and
    managing helpdesk tickets, handling attachments and associating
    them with customers, helpdesk teams and other relevant elements.

    The `res_partner`, `helpdesk_team`, `mail_alias`, and
    `ir_attachment` properties give access to instances related to
    customers, helpdesk teams, email aliases and attachments,
    respectively.

    :param str api_host: API host. Inherited from the base class.
    :param str api_database: API database. Inherited from the base
        class.
    :param str api_user: API user. Inherited from the base class.
    :param str api_password: API password. Inherited from the base
        class.
    """

    model = 'helpdesk.ticket'

    @property
    def res_partner(self) -> ResPartner:
        """ResPartner instance sharing the same connection."""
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
        """HelpdeskTeam instance sharing the same connection."""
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
        """MailAlias instance sharing the same connection."""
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
        """IrAttachment instance sharing the same connection."""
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
        Create a new helpdesk ticket in Odoo.

        :param str partner_name: Name of the customer associated with
            the ticket.
        :param str partner_email: Customer email address.
        :param topic: Ticket topic or category (tag used in
            ``tag_ids`` if ``extra_data`` does not provide it).
        :type topic: int or str
        :param str subject: Ticket subject.
        :param str message: Message or detailed description of the
            ticket.
        :param int team_id: ID of the helpdesk team.
        :param list attachments: List of attachments for the ticket
            (optional).
        :param dict extra_data: Additional data for the ticket
            (optional).
        :return: Dictionary with the information of the created
            ticket.
        :rtype: OdooRecord
        :raises OdooApiError: If the team information cannot be
            retrieved or the ticket cannot be created.
        """
        if attachments is None:
            attachments = []
        if extra_data is None:
            extra_data = {}
        # create or get the partner
        partner_id = self._get_or_create_partner(partner_name, partner_email)
        # get the team information
        team = self.helpdesk_team.search(domains=[['id', '=', team_id]])
        if not team:
            raise OdooApiError(
                'No es posible recuperar la información del equipo. '
                f'Valide que el equipo del ID {team_id} exista.'
            )
        # build the structure with the ticket data to send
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
        # get the created ticket
        ticket = self.read(domains=[ticket_id])
        if not ticket:
            raise OdooApiError(
                f'Error al leer el ticket creado con ID {ticket_id}'
            )
        # return the ticket information
        return ticket[0]

    def _get_or_create_partner(
        self, partner_name: str, partner_email: str
    ) -> int:
        """
        Get or create a customer (partner) in Odoo.

        :param str partner_name: Customer name.
        :param str partner_email: Customer email address.
        :return: ID of the customer in Odoo.
        :rtype: int
        """
        # normalize the email
        partner_email = str(partner_email).lower()
        # get the partner information
        domains_partner = [['email', '=', partner_email]]
        partner = self.res_partner.search(domains=domains_partner)
        if partner:
            return partner[0]
        # if it does not exist, create the partner
        partner_data = {
            'name': partner_name,
            'type': 'contact',
            'company_type': 'person',
            'email': partner_email,
        }
        return self.res_partner.create(action_data=[partner_data])
