"""
Sphinx configuration for the odoo_api_client documentation.

For the full list of built-in configuration values, see:
https://www.sphinx-doc.org/en/master/usage/configuration.html
"""

import os
import sys
from importlib.metadata import version as package_version

# Add the source code of the odoo_api_client package to the PATH
sys.path.insert(0, os.path.abspath('..'))

# -- Project information -----------------------------------------------------

project = 'odoo_api_client'
author = 'Derafu'
# Sphinx alias of `copyright`, which would shadow the Python builtin
project_copyright = '2026, Derafu'
release = package_version(project)
version = release

# -- General configuration ---------------------------------------------------

extensions = ['sphinx.ext.autodoc', 'sphinx.ext.intersphinx']

# links to the Python documentation for standard library types
intersphinx_mapping = {'python': ('https://docs.python.org/3.14', None)}

templates_path = ['_templates']
exclude_patterns = ['_build', 'Thumbs.db', '.DS_Store']

language = 'en'

# -- Options for HTML output -------------------------------------------------

html_theme = 'sphinx_rtd_theme'
