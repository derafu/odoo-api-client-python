"""Module for managing countries in Odoo."""

from ... import ApiBase


class ResCountry(ApiBase):

    """
    Client for countries in Odoo.

    Extends `ApiBase`, providing functionality to work with the
    `res.country` model. It is used to manage country-related
    information, including names, codes and regional settings.

    :param str api_host: API host.
    :param str api_database: API database.
    :param str api_user: API user.
    :param str api_password: API password.
    """

    model = 'res.country'
