"""Module for sending journal entries in Odoo."""

from ... import ApiBase


class AccountMoveSend(ApiBase):

    """
    Client for sending journal entries in Odoo.

    This class inherits from `ApiBase`, using its functionality to
    connect to and operate on the Odoo API. It focuses specifically on
    the `account.move.send` model, which is used to manage sending
    invoices or journal entries in Odoo, allowing actions such as
    preparing these documents and sending them by email.

    With this class, tasks such as sending invoices to customers can be
    automated, integrating Odoo functionality into external
    applications or automated processes.

    :param str api_host: API host. Inherited from the base class.
    :param str api_database: API database. Inherited from the base class.
    :param str api_user: API user. Inherited from the base class.
    :param str api_password: API password. Inherited from the base class.
    """

    model = 'account.move.send'
