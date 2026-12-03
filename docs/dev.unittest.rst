Tests
=====

The tests use pytest and are in two folders.

Unit tests
----------

The unit tests (``tests/unit``) use a fake Odoo (``tests/unit/fake_odoo.py``)
that records the calls and returns the scheduled responses, so they need no
connection or configuration. Run them, with the minimum coverage of 95%,
from the root of the project:

.. code:: shell

    make tests

To run a single test file, or the tests whose name matches an expression,
call pytest from the environment:

.. code:: shell

    venv/bin/pytest tests/unit/test_mailing_subscription.py
    venv/bin/pytest -k helpdesk

Integration tests
-----------------

The integration tests (``tests/integration``) run against a real Odoo and
**create and modify data** in it, so use a test instance. They read the
credentials and test data from ``tests/test.env``; copy it from
``tests/test.env-dist`` and fill in the values:

.. code:: shell

    cp tests/test.env-dist tests/test.env
    make tests-integration

``make tests`` and ``make check`` do not run them (pytest excludes the
``integration`` marker by default). A test whose variables are not set in
``tests/test.env`` is skipped.
