#
# Odoo: Cliente de API en Python - Pruebas.
# Copyright (C) Dinn Odoo <https://www.dinnodoo.com>
#

"""Variables de entorno de las pruebas de integración."""

from os import getenv

import pytest


def required_env(name: str) -> str:
    """
    Obtiene una variable de entorno necesaria para una prueba.

    :param str name: Nombre de la variable.
    :return: Valor de la variable, sin espacios al inicio ni al final.
    :rtype: str
    :raises pytest.skip.Exception: Si la variable no está definida, para
        saltar la prueba.
    """
    value = getenv(name, '').strip()
    if not value:
        pytest.skip(f'No se especificó {name} en tests/test.env.')
    return value


def is_verbose() -> bool:
    """
    Indica si las pruebas deben mostrar información detallada.

    Se activa con ``TEST_VERBOSE=1`` (y ``pytest -s`` para verla).

    :return: Si se muestra información detallada.
    :rtype: bool
    """
    return bool(int(getenv('TEST_VERBOSE', '0')))
