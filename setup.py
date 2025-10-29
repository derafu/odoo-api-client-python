#
# Odoo: Cliente de API en Python.
# Copyright (C) Dinn Odoo <https://www.dinnodoo.com>
#

"""Configuración de instalación del paquete odoo_api_client."""

# Always prefer setuptools over distutils
# To use a consistent encoding
from codecs import open as codec_open
from os import path

from setuptools import find_packages, setup

here = path.abspath(path.dirname(__file__))

# Get the long description from the README file
with codec_open(path.join(here, 'README.rst'), encoding='utf-8') as f:
    long_description = f.read()

setup(

    name='odoo_api_client',

    # Versions should comply with PEP440
    version='3.4.0',

    description=(
        'Cliente para realizar la integración con los servicios '
        'web de Odoo desde Python.'
    ),
    long_description="\n"+long_description,

    # The project's main homepage.
    url='https://github.com/sascocl/odoo-api-client-python',

    # Author details
    author='Dinn Odoo',
    author_email='dev@dinnodoo.com',

    # Choose your license
    license='Custom License',

    # See https://pypi.python.org/pypi?%3Aaction=list_classifiers
    classifiers=[
        # How mature is this project? Common values are
        #   3 - Alpha
        #   4 - Beta
        #   5 - Production/Stable
        'Development Status :: 5 - Production/Stable',

        # Indicate who your project is intended for
        'Intended Audience :: Developers',
        'Topic :: Software Development :: Build Tools',

        # Pick your license as you wish (should match "license" above)
        'License :: Other/Proprietary License',

        # Specify the Python versions you support here. In particular, ensure
        # that you indicate whether you support Python 2, Python 3 or both.
        'Programming Language :: Python :: 3',
    ],

    # What does your project relate to?
    keywords='Integración con Odoo.',

    # You can just specify the packages manually here if your project is
    # simple. Or you can use find_packages().
    packages=find_packages(exclude=['contrib', 'docs', 'tests']),

    # List run-time dependencies here
    install_requires=['requests'],

)
