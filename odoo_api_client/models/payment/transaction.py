"""Module for managing payment transactions in Odoo."""

from ... import ApiBase


class PaymentTransaction(ApiBase):

    """
    Client for payment transactions in Odoo.

    This class extends `ApiBase`, providing functionality specific to
    the `payment.transaction` model in Odoo. It is mainly used to
    manage and access information related to payment transactions,
    such as online payments, transaction status, amounts, currencies
    and more.

    :param str api_host: API host.
    :param str api_database: API database.
    :param str api_user: API user.
    :param str api_password: API password.
    """

    model = 'payment.transaction'
