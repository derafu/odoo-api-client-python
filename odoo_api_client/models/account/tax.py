"""Module for managing taxes in Odoo."""

from ... import ApiBase


class AccountTax(ApiBase):

    """
    Client for taxes in Odoo.

    This class extends `ApiBase`, providing functionality specific to
    the `account.tax` model in Odoo. It is used to manage the taxes
    related to financial transactions in the Odoo accounting system.

    :param str api_host: API host. Inherited from the base class.
    :param str api_database: API database. Inherited from the base class.
    :param str api_user: API user. Inherited from the base class.
    :param str api_password: API password. Inherited from the base class.
    """

    model = 'account.tax'
