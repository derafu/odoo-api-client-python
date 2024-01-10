from ... import ApiBase

class HelpdeskTeam(ApiBase):
    """
    Clase para interactuar con los equipos de soporte (Helpdesk Teams) en Odoo a través de la API.

    Esta clase extiende `ApiBase`, proporcionando funcionalidades específicas para operar con el modelo `helpdesk.team` en Odoo.
    Se utiliza para gestionar equipos de soporte técnico, incluyendo la configuración de sus propiedades y el manejo de sus operaciones.

    :param str api_host: Host de la API. Se obtiene de la clase base.
    :param str api_database: Base de datos de la API. Se obtiene de la clase base.
    :param str api_user: Usuario de la API. Se obtiene de la clase base.
    :param str api_password: Contraseña de la API. Se obtiene de la clase base.
    """

    def __init__(self, api_host, api_database, api_user, api_password):
        super().__init__(api_host, api_database, api_user, api_password)
        self.model = 'helpdesk.team'
