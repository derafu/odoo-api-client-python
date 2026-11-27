"""Module for managing sales order lines in Odoo."""

from ... import ApiBase


class SaleOrderLine(ApiBase):

    """
    Client for sales order lines in Odoo.

    This class extends `ApiBase`, providing functionality specific to
    the `sale.order.line` model in Odoo. It is used to manage the
    detail lines of sales orders, including products, quantities,
    prices and other data related to the specific items within a
    sales order.

    :param str api_host: API host. Inherited from the base class.
    :param str api_database: API database. Inherited from the base class.
    :param str api_user: API user. Inherited from the base class.
    :param str api_password: API password. Inherited from the base class.
    """

    model = 'sale.order.line'
