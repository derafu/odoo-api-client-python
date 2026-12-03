Examples
========

All the examples assume that the credentials are set in environment
variables (see :doc:`gettingstarted.setup`).

Generic client
--------------

:meth:`~odoo_api_client.ApiClient.client_execute_kw` calls a method of a
model. ``domains`` are the positional arguments of the method and
``action_data`` its keyword arguments:

.. code-block:: python

    from odoo_api_client import ApiClient

    client = ApiClient()

    # Companies, with only some fields
    companies = client.client_execute_kw(
        'res.partner',
        'search_read',
        domains=[[['is_company', '=', True]]],
        action_data={'fields': ['id', 'name', 'vat'], 'limit': 10},
    )

    # A record by its ID
    partner = client.client_execute_kw('res.partner', 'read', domains=[5])

Specific clients
----------------

The specific clients give the same methods without the model name:

.. code-block:: python

    from odoo_api_client.models.res.partner import ResPartner

    partners = ResPartner()

    ids = partners.search([['is_company', '=', True]])
    companies = partners.search_read(
        [['is_company', '=', True]],
        action_data={'fields': ['id', 'name', 'vat']},
    )
    new_id = partners.create([{'name': 'ACME', 'is_company': True}])
    partners.write([new_id], {'phone': '+56 2 2345 6789'})

Some add methods for their model. For example, a sale order with its lines,
products and company:

.. code-block:: python

    from odoo_api_client.models.sale.order import SaleOrder

    order = SaleOrder().get_sale_order(42)

And the mailing lists:

.. code-block:: python

    from odoo_api_client.models.mailing.subscription import (
        MailingSubscription,
    )

    subscriptions = MailingSubscription()

    subscriptions.add_to_mailing('Jane Doe', 'jane@example.com', list_id=3)
    subscriptions.remove_from_mailing('jane@example.com', 3, opt_out=True)
    contacts = subscriptions.get_emails_from_list(3, include_opted_out=False)

The boolean options (``opt_out`` and ``include_opted_out``) are
keyword-only: they must be passed by name.

Many2one fields
---------------

Odoo returns a many2one field as ``[id, name]``, or ``False`` when it is
empty. :func:`~odoo_api_client.many2one_id` and
:func:`~odoo_api_client.many2one_name` read each part:

.. code-block:: python

    from odoo_api_client import many2one_id, many2one_name

    many2one_id([7, 'ACME'])     # 7
    many2one_name([7, 'ACME'])   # 'ACME'
    many2one_id(False)           # None

Errors
------

Client errors are raised as :class:`~odoo_api_client.OdooApiError`, which
has the message (``message``) and, when Odoo provides it, the error code
(``code``):

.. code-block:: python

    from odoo_api_client import OdooApiError

    try:
        client.client_execute_kw('res.partner', 'read', domains=[5])
    except OdooApiError as error:
        print(error.code, error.message)
