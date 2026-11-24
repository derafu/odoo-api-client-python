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

Desarrollo
----------

Requiere Python 3.14. La configuración del proyecto, sus dependencias y las
herramientas de desarrollo están en ``pyproject.toml``. El entorno virtual
``venv`` se crea con:

.. code:: shell

    make PYTHON=python3.14 install-dev

Si ya existe un ``venv`` con otra versión de Python, se debe eliminar antes
(``rm -rf venv``), ya que el Makefile no recrea un entorno existente.

Verificaciones (las mismas que ejecuta el CI):

.. code:: shell

    make check      # lint + typecheck + tests
    make lint       # ruff check
    make typecheck  # mypy y pyright en modo estricto
    make tests      # pruebas unitarias con cobertura mínima de 95%

Las pruebas unitarias (``tests/unit``) usan un Odoo simulado, sin conexión.

Las pruebas de integración (``tests/integration``) se ejecutan contra un
Odoo real y **crean y modifican datos** en él. Usan las variables de
``tests/test.env`` (copiar desde ``tests/test.env-dist``) y no se ejecutan
con ``make tests``:

.. code:: shell

    make tests-integration

Para generar el paquete en ``dist/`` y publicarlo en PyPI (público), con las
credenciales de ``~/.pypirc`` o de ``TWINE_USERNAME``/``TWINE_PASSWORD``:

.. code:: shell

    make build
    make upload

Para generar la documentación con Sphinx:

.. code:: shell

    make docs
