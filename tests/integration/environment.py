"""Environment variables for the integration tests."""

from os import getenv

import pytest


def required_env(name: str) -> str:
    """
    Get an environment variable required by a test.

    :param str name: Name of the variable.
    :return: Value of the variable, without leading or trailing spaces.
    :rtype: str
    :raises pytest.skip.Exception: If the variable is not defined, to
        skip the test.
    """
    value = getenv(name, '').strip()
    if not value:
        pytest.skip(f'No se especificó {name} en tests/test.env.')
    return value


def is_verbose() -> bool:
    """
    Tell whether the tests should show detailed output.

    It is enabled with ``TEST_VERBOSE=1`` (and ``pytest -s`` to see it).

    :return: Whether detailed output is shown.
    :rtype: bool
    """
    return bool(int(getenv('TEST_VERBOSE', '0')))
