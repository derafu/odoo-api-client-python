"""Module for managing product templates in Odoo."""

from ... import ApiBase


class ProductTemplate(ApiBase):

    """
    Client for product templates in Odoo.

    This class extends `ApiBase`, providing functionality specific to
    the `product.template` model in Odoo. It is used to manage product
    templates, which are the master records for creating product
    variants in Odoo. Product templates hold information such as the
    product name, description, prices and other relevant settings.

    :param str api_host: API host. Inherited from the base class.
    :param str api_database: API database. Inherited from the base class.
    :param str api_user: API user. Inherited from the base class.
    :param str api_password: API password. Inherited from the base class.
    """

    model = 'product.template'
