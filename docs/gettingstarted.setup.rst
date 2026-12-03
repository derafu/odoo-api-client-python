Configuration
=============

Before using the client, consider two things:

1. The type of client to use.
2. The credentials of the Odoo instance.

Generic client vs specific clients
----------------------------------

The library offers two ways to access Odoo:

1.  Generic client, :class:`~odoo_api_client.ApiClient`: it calls any
    method of any Odoo model with
    :meth:`~odoo_api_client.ApiClient.client_execute_kw`, giving the name
    of the model and of the method. It is the most flexible option: it works
    with any model, including custom ones.

2.  Specific clients: one class per Odoo model, in
    :mod:`odoo_api_client.models`, such as
    :class:`~odoo_api_client.models.res.partner.ResPartner` (``res.partner``)
    or :class:`~odoo_api_client.models.sale.order.SaleOrder`
    (``sale.order``). They all inherit from
    :class:`~odoo_api_client.ApiBase`, which offers ``search``,
    ``search_read``, ``search_count``, ``read``, ``create``, ``write`` and
    ``unlink``; some add methods for that model, such as
    :meth:`~odoo_api_client.models.sale.order.SaleOrder.get_sale_order`.

Credentials
-----------

The simplest and recommended option is to set the credentials in
environment variables, which the client reads automatically:

.. code:: shell

    export ODOO_API_HOST="https://your-company.odoo.com"
    export ODOO_API_DATABASE="your-database"
    export ODOO_API_USER="api-user@example.com"
    export ODOO_API_PASSWORD="api-password-or-key"

Without environment variables, give the credentials when creating the
client. The same arguments work for the generic client and for every
specific client:

.. code-block:: python

    from odoo_api_client import ApiClient
    from odoo_api_client.models.res.partner import ResPartner

    client = ApiClient(
        'https://your-company.odoo.com',
        'your-database',
        'api-user@example.com',
        'api-password-or-key',
    )
    partners = ResPartner(
        api_host='https://your-company.odoo.com',
        api_database='your-database',
        api_user='api-user@example.com',
        api_password='api-password-or-key',
    )

A credential that is neither given nor set in its environment variable
raises :class:`~odoo_api_client.OdooApiError` (for example,
``ODOO_API_HOST missing``).

The client authenticates with Odoo when it is created.

.. note::

    Each call to Odoo waits 2 seconds before it is sent, to avoid the
    HTTP 429 (too many requests) errors of Odoo. Keep this in mind when a
    process makes many calls.
