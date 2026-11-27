"""Module for managing journal items in Odoo."""

from ... import ApiBase


class AccountMoveLine(ApiBase):

    """
    Client for journal items in Odoo.

    This class inherits from `ApiBase`, using its functionality to
    connect to and operate on the Odoo API. It focuses specifically on
    the `account.move.line` model, which represents the lines of
    journal entries in Odoo.

    :param str api_host: API host. Inherited from the base class.
    :param str api_database: API database. Inherited from the base class.
    :param str api_user: API user. Inherited from the base class.
    :param str api_password: API password. Inherited from the base class.
    """

    model = 'account.move.line'
