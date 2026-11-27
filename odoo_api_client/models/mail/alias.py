"""Module for managing email aliases in Odoo."""

from ... import ApiBase


class MailAlias(ApiBase):

    """
    Client for email aliases in Odoo.

    Extends `ApiBase`, providing functionality to work with the
    `mail.alias` model. It is used to manage email aliases, which are
    email addresses linked to specific models in Odoo.

    :param str api_host: API host.
    :param str api_database: API database.
    :param str api_user: API user.
    :param str api_password: API password.
    """

    model = 'mail.alias'
