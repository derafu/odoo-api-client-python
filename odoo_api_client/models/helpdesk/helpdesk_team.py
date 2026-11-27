"""Module for managing helpdesk teams in Odoo."""

from ... import ApiBase


class HelpdeskTeam(ApiBase):

    """
    Client for helpdesk teams in Odoo.

    This class extends `ApiBase`, providing functionality specific to
    the `helpdesk.team` model in Odoo. It is used to manage helpdesk
    teams, including configuring their properties and handling their
    operations.

    :param str api_host: API host. Inherited from the base class.
    :param str api_database: API database. Inherited from the base class.
    :param str api_user: API user. Inherited from the base class.
    :param str api_password: API password. Inherited from the base class.
    """

    model = 'helpdesk.team'
