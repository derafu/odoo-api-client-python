"""Fixtures for the integration tests."""

from pathlib import Path

import pytest
from dotenv import load_dotenv

from tests.integration.environment import is_verbose

ENV_FILE = Path(__file__).resolve().parent.parent / 'test.env'


@pytest.fixture(scope='session', autouse=True)
def odoo_environment() -> None:
    """
    Load the variables from ``tests/test.env`` before the tests.

    It is only used when running the integration tests, so the unit tests
    do not depend on that file.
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
    Tell whether detailed output is shown (``TEST_VERBOSE``).

    It is read after ``tests/test.env`` is loaded, because pytest runs the
    autouse fixtures of the same scope first.

    :return: Whether detailed output is shown.
    :rtype: bool
    """
    return is_verbose()
