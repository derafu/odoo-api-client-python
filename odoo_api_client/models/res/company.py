"""Module for managing companies in Odoo."""

from ... import ApiBase


class ResCompany(ApiBase):

    """
    Client for companies in Odoo.

    This class extends `ApiBase`, providing functionality specific to
    the `res.company` model in Odoo. It is used to manage company
    information, including data such as the company name, address,
    tax settings, etc.

    :param str api_host: API host.
    :param str api_database: API database.
    :param str api_user: API user.
    :param str api_password: API password.
    """

    model = 'res.company'
