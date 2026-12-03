Installation and upgrade
========================

odoo-api-client requires Python 3.13 or newer; it is tested on Python 3.13,
3.14 and 3.15.

Install it in a virtual environment with pip:

.. code:: shell

    python3 -m venv venv
    source venv/bin/activate
    pip install odoo-api-client

Upgrade it with pip:

.. code:: shell

    pip install odoo-api-client --upgrade

The package is named ``odoo-api-client`` and is imported as
``odoo_api_client``. It has no dependencies: it uses ``xmlrpc.client`` from
the standard library.
