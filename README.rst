Odoo API Client Python
======================

Cliente de API para realizar la integración con los servicios web de Odoo desde Python.

.. code:: shell

    pip install git+ssh://git@github.com/sascocl/odoo-api-client-python.git#egg=odoo_api_client

Autenticación en Odoo
----------------------------

Lo más simple, y recomendado, es usar variables de entorno con las credenciales
de autenticación de la API de Odoo. Las cuales serán reconocidas
automáticamente por el cliente de la API.

.. code:: shell

    export ODOO_API_HOST="api-host-odoo"
    export ODOO_API_DATABASE="api-name-database-odoo"
    export ODOO_API_USER="api-user-odoo"
    export ODOO_API_PASSWORD="api-password-odoo"

Si no se desea usar variables de entorno, al instanciar los objetos se
deberán indicar las credenciales de autenticación. Ejemplo con el cliente genérico:

.. code:: python

    from odoo_api_client import ApiClient
    ODOO_API_HOST="api-host-odoo"
    ODOO_API_DATABASE="api-name-database-odoo"
    ODOO_API_USER="api-user-odoo"
    ODOO_API_PASSWORD="api-password-odoo"
    client = ApiClient(ODOO_API_HOST, ODOO_API_DATABASE, ODOO_API_USER, ODOO_API_PASSWORD)

El siguiente es un ejemplo con el cliente específico de HelpdeskTicket.

.. code:: python

    from odoo_api_client.models.helpdesk.helpdesk_ticket import HelpdeskTicket
    ODOO_API_HOST="api-host-odoo"
    ODOO_API_DATABASE="api-name-database-odoo"
    ODOO_API_USER="api-user-odoo"
    ODOO_API_PASSWORD="api-password-odoo"
    helpdesk_ticket_client = HelpdeskTicket(ODOO_API_HOST, ODOO_API_DATABASE, ODOO_API_USER, ODOO_API_PASSWORD)
