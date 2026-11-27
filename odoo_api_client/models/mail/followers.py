"""Module for managing followers in Odoo."""

from collections.abc import Sequence

from ... import ApiBase, OdooParam, OdooRecord, many2one_id, record_id
from ..res.partner import ResPartner
from ..res.user import ResUser


class MailFollowers(ApiBase):

    """
    Client for followers in Odoo.

    This class extends `ApiBase`, providing functionality specific to
    the `mail.followers` model in Odoo. It allows adding and removing
    followers on various models such as Helpdesk tickets, customer
    records and others.

    The class makes it easier to manage participation and following
    on different Odoo records, allowing fine-grained control over who
    receives notifications and updates.

    :param str api_host: API host. Inherited from the base class.
    :param str api_database: API database. Inherited from the base
        class.
    :param str api_user: API user. Inherited from the base class.
    :param str api_password: API password. Inherited from the base
        class.
    """

    model = 'mail.followers'

    @property
    def res_user(self) -> ResUser:
        """ResUser instance sharing the same connection."""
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
        """ResPartner instance sharing the same connection."""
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
        Remove a follower from a specific record in Odoo.

        This method finds and deletes a follower based on the model,
        the record ID and the partner ID.

        :param str res_model: Model of the record the follower is
            associated with.
        :param int res_id: ID of the record the follower will be
            removed from.
        :param int partner_id: ID of the follower (partner) to remove.
        :return: True if the follower was removed successfully, False
            otherwise.
        :rtype: bool
        """
        follower_record = self.search(
            domains=[
                ['res_model', '=', res_model],
                ['res_id', '=', res_id],
                ['partner_id', '=', partner_id],
            ]
        )
        # If the follower was found, delete it
        if follower_record:
            self.unlink(domains=follower_record)
            return True
        return False

    def add_follower_to_record(
        self, res_model: str, res_id: int, partner_id: int
    ) -> list[OdooRecord]:
        """
        Add a follower to a specific record in Odoo.

        This method creates a new follower record, associating it with
        a specific model and record ID, based on the partner ID.

        :param str res_model: Model of the record the follower will be
            associated with.
        :param int res_id: ID of the record the follower will be added
            to.
        :param int partner_id: ID of the follower (partner) to add.
        :return: Information of the created follower record.
        :rtype: list[OdooRecord]
        """
        # Create the follower for the given model and record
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
        Remove a follower from a specific record in Odoo.

        This method finds and deletes a follower based on the model,
        the record ID and the user ID. Users that do not exist or have
        no partner are skipped.

        :param str res_model: Model of the record the follower is
            associated with.
        :param int res_id: ID of the record the follower will be
            removed from.
        :param list users_id:  List of IDs of the users to remove.
        :return: list List of the removed users.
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
        Remove a follower from a specific record in Odoo.

        This method finds and deletes a follower based on the model,
        the record ID and the partner ID. Partners that do not exist
        are skipped.

        :param str res_model: Model of the record the follower is
            associated with.
        :param int res_id: ID of the record the follower will be
            removed from.
        :param list partners_id:  List of partner IDs to remove.
        :return: list List of the removed partners.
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
