#
# Odoo: Cliente de API en Python - Pruebas Unitarias.
# Copyright (C) Dinn Odoo <https://www.dinnodoo.com>
#

"""Script para ejecutar las pruebas unitarias del proyecto."""

import argparse
import os
import sys
import unittest
from typing import Any, cast

from dotenv import load_dotenv

# Modificar directorio para incluir el repositorio al PATH de Python
# y se encuentre el módulo de odoo sin tener que instalarlo
app_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, app_dir)

# Clase especial para resultado de los tests
class CustomTestResult(unittest.TextTestResult):

    """Resultado personalizado para mostrar errores de manera clara."""

    def addFailure(
        self,
        test: unittest.case.TestCase,
        err: Any
    ) -> None:
        exception_type, value, traceback = err
        if exception_type is AssertionError:
            self.stream.writeln(f"\nFAIL: {test.id()}")
            self.stream.writeln(f"Assertion Error: {value}")
        else:
            # Manejo estándar para otros errores
            super().addFailure(test, err)

# Directorio de tests
tests_dir = os.path.dirname(os.path.abspath(__file__))

# Cargar variables de entorno para los tests
if not load_dotenv(os.path.join(tests_dir, 'test.env')):
    print(
        "\n[Error] No fue posible cargar las variables de entorno "
        "para los tests."
    )
    print(
        f"Corroborar que exista el archivo {tests_dir}/test.env y "
        f"posea las variables definidas.\n"
    )
    sys.exit()

# Determinar si se pidió un test específico o se ejecutan todos
parser = argparse.ArgumentParser(
    description='Ejecución de los casos de prueba'
)
parser.add_argument(
    'test_case',
    nargs = '?',
    default = None,
    help = (
        'Permite especificar un test a ejecutar '
        '(ej: "odoo.test_account")'
    )
)
args = parser.parse_args()

# Cargar el test solicitado o todos del directorio de tests
loader = unittest.TestLoader()
suite = (
    loader.loadTestsFromName(args.test_case) if args.test_case
    else loader.discover(tests_dir)
)

# Ejecutar los tests
runner = unittest.TextTestRunner(
    failfast=True,
    resultclass=cast(Any, CustomTestResult)  # type: ignore
)
runner.run(suite)
