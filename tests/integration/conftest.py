#
# Odoo: Cliente de API en Python - Pruebas.
# Copyright (C) Dinn Odoo <https://www.dinnodoo.com>
#

"""Fixtures de las pruebas de integración."""

from pathlib import Path

import pytest
from dotenv import load_dotenv

from tests.integration.environment import is_verbose

ENV_FILE = Path(__file__).resolve().parent.parent / 'test.env'


@pytest.fixture(scope='session', autouse=True)
def odoo_environment() -> None:
    """
    Carga las variables de ``tests/test.env`` antes de las pruebas.

    Solo se usa al ejecutar las pruebas de integración, por lo que las
    pruebas unitarias no dependen de ese archivo.
    """
    if not load_dotenv(ENV_FILE):
        pytest.fail(
            f'No fue posible cargar las variables de entorno para las '
            f'pruebas. Corroborar que exista el archivo {ENV_FILE} y '
            f'posea las variables definidas (ver tests/test.env-dist).'
        )


@pytest.fixture(scope='session')
def verbose() -> bool:
    """
    Indica si se muestra información detallada (``TEST_VERBOSE``).

    Se lee después de cargar ``tests/test.env``, porque pytest ejecuta
    primero las fixtures autouse del mismo alcance.

    :return: Si se muestra información detallada.
    :rtype: bool
    """
    return is_verbose()
