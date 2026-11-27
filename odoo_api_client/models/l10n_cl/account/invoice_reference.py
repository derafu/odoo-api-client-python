"""Module for invoice references in the Chilean localization."""

from .... import ApiBase


class L10nClAccountInoiceReference(ApiBase):

    """
    Client for Chilean invoice references in Odoo.

    This class extends `ApiBase`, providing functionality specific to
    the `l10n_cl.account.invoice.reference` model in Odoo. It is used
    to manage the references linked to invoices in the context of the
    Chilean accounting localization. This includes managing data such
    as document references, reference codes, reference reasons and
    other elements related to invoices in Chile.

    :param str api_host: API host. Inherited from the base class.
    :param str api_database: API database. Inherited from the base class.
    :param str api_user: API user. Inherited from the base class.
    :param str api_password: API password. Inherited from the base class.
    """

    model = 'l10n_cl.account.invoice.reference'
