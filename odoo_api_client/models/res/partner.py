"""Module for managing partners in Odoo."""

from ... import ApiBase


class ResPartner(ApiBase):

    """
    Client for partners in Odoo.

    Extends `ApiBase`, providing functionality to work with the
    `res.partner` model. It is used to manage partner information,
    including names, contacts, addresses and tax data.

    :param str api_host: API host.
    :param str api_database: API database.
    :param str api_user: API user.
    :param str api_password: API password.
    """

    model = 'res.partner'
