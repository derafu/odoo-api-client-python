"""Module for managing mailing opt-out reasons."""

from ... import ApiBase, OdooRecord


class MailingSubscriptionOptout(ApiBase):

    """
    Client for managing mailing opt-out reasons.

    This class extends `ApiBase`, providing functionality specific to
    the `mailing.subscription.optout` model in Odoo. It allows
    retrieving the opt-out reasons available when users unsubscribe
    from mailing lists.

    Opt-out reasons typically include options such as "I'm no longer
    interested", "I receive too many emails", "Other", etc.

    :param str api_host: API host. Inherited from the base class.
    :param str api_database: API database. Inherited from the base
        class.
    :param str api_user: API user. Inherited from the base class.
    :param str api_password: API password. Inherited from the base
        class.
    """

    model = 'mailing.subscription.optout'

    def get_all_reasons(self) -> list[OdooRecord]:
        """
        Get all available opt-out reasons.

        :return: List of dictionaries with each reason's information.
            Each dictionary contains: 'id', 'name'.
        :rtype: list[OdooRecord]
        """
        # Search for IDs greater than 0 to get them all.
        reasons = self.search_read(
            [['id', '>', 0]],
            action_data={'fields': ['id', 'name'], 'order': 'sequence, id'},
        )
        return reasons

    def find_by_name(self, name: str) -> list[OdooRecord]:
        """
        Find an opt-out reason by name.

        :param str name: Name of the reason to search for (may be
            partial, case-insensitive).
        :return: List of reasons matching the given name.
        :rtype: list[OdooRecord]
        """
        reasons = self.search_read(
            [['name', 'ilike', name]], action_data={'fields': ['id', 'name']}
        )
        return reasons
