"""Sphinx configuration for the odoo-api-client documentation."""

from importlib.metadata import version as package_version

project = 'odoo-api-client'
author = 'Derafu'
# Sphinx alias of `copyright`, which would shadow the Python builtin
project_copyright = '2026, Derafu'
release = package_version(project)
version = release

extensions = [
    'sphinx.ext.autodoc',
    'sphinx.ext.intersphinx',
    'sphinx.ext.viewcode',
]

exclude_patterns = ['_build', 'Thumbs.db', '.DS_Store']
language = 'en'

# API reference generated from the docstrings, in source order
autodoc_member_order = 'bysource'

# 'docs.python.org/3' is always the newest Python release
intersphinx_mapping = {'python': ('https://docs.python.org/3', None)}

# report every reference that cannot be resolved
nitpicky = True

html_theme = 'sphinx_rtd_theme'
