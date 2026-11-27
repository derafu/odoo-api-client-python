"""Module for document types in the LATAM localization."""

from .... import ApiBase


class L10nLatamDocumentType(ApiBase):

    """
    Client for LATAM document types in Odoo.

    This class extends `ApiBase`, providing functionality specific to
    the `l10n_latam.document.type` model in Odoo. It is used to manage
    document types related to the accounting localizations of Latin
    American countries, such as invoice types, credit notes and other
    accounting documents relevant to the region.

    :param str api_host: API host. Inherited from the base class.
    :param str api_database: API database. Inherited from the base class.
    :param str api_user: API user. Inherited from the base class.
    :param str api_password: API password. Inherited from the base class.
    """

    model = 'l10n_latam.document.type'
