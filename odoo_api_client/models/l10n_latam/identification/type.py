"""Module for identification types in the LATAM localization."""

from .... import ApiBase


class L10nLatamIdentificationType(ApiBase):

    """
    Client for LATAM identification types in Odoo.

    This class extends `ApiBase`, providing functionality specific to
    the `l10n_latam.identification.type` model in Odoo. It is used to
    manage the personal or business identification types used in
    Latin American countries.

    :param str api_host: API host.
    :param str api_database: API database.
    :param str api_user: API user.
    :param str api_password: API password.
    """

    model = 'l10n_latam.identification.type'
