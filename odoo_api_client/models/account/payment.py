"""Module for managing payments in Odoo."""

from ... import ApiBase


class AccountPayment(ApiBase):

    """
    Client for payments in Odoo.

    This class extends `ApiBase`, providing functionality specific to
    the `account.payment` model in Odoo. It is used to manage payments,
    which include transactions such as receipts and payments in the
    Odoo accounting system.

    :param str api_host: API host. Inherited from the base class.
    :param str api_database: API database. Inherited from the base class.
    :param str api_user: API user. Inherited from the base class.
    :param str api_password: API password. Inherited from the base class.
    """

    model = 'account.payment'
