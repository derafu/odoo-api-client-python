"""Module for managing mailing contacts in Odoo."""

from ... import ApiBase


class MailingContact(ApiBase):

    """
    Client for managing mailing contacts.

    This class extends `ApiBase`, providing functionality specific to
    the `mailing.contact` model in Odoo. It allows creating, reading,
    updating and deleting mailing contacts, as well as associating
    them with mailing lists and managing their subscription status.

    The class makes it easier to administer mailing contacts in email
    marketing campaigns, allowing these contacts to be included in
    specific lists and managed centrally through the API.

    :param str api_host: API host. Inherited from the base class.
    :param str api_database: API database. Inherited from the base
        class.
    :param str api_user: API user. Inherited from the base class.
    :param str api_password: API password. Inherited from the base
        class.
    """

    model = 'mailing.contact'
