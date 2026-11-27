"""Module for managing messages in Odoo."""

from ... import ApiBase


class MailMessage(ApiBase):

    """
    Client for email messages in Odoo.

    Extends `ApiBase`, providing functionality to work with the
    `mail.message` model. It is used to manage email messages,
    including emails sent and received in Odoo.

    :param str api_host: API host.
    :param str api_database: API database.
    :param str api_user: API user.
    :param str api_password: API password.
    """

    model = 'mail.message'
