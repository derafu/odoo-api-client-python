"""Module for managing users in Odoo."""

from ... import ApiBase


class ResUser(ApiBase):

    """
    Client for users in Odoo.

    Extends `ApiBase`, providing functionality to work with the
    `res.users` model. It is used to manage information about system
    users, including credentials, roles and personal settings.

    :param str api_host: API host.
    :param str api_database: API database.
    :param str api_user: API user.
    :param str api_password: API password.
    """

    model = 'res.users'
