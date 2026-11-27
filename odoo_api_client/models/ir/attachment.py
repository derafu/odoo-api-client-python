"""Module for managing attachments in Odoo."""

from ... import ApiBase


class IrAttachment(ApiBase):

    """
    Client for attachments (IrAttachment) in Odoo.

    This class extends `ApiBase`, providing functionality specific to
    the `ir.attachment` model in Odoo. It is used to manage attached
    files, which may include documents, images and other files linked
    to records in Odoo.

    :param str api_host: API host. Inherited from the base class.
    :param str api_database: API database. Inherited from the base class.
    :param str api_user: API user. Inherited from the base class.
    :param str api_password: API password. Inherited from the base class.
    """

    model = 'ir.attachment'
