from ... import ApiBase

class ResCompany(ApiBase):
    """
    Clase para interactuar con las compañías en Odoo a través de la API.

    Esta clase extiende `ApiBase`, proporcionando funcionalidades específicas para operar con el modelo `res.company` en Odoo.
    Se utiliza para gestionar información de las compañías, incluyendo datos como nombre de la compañía, dirección, configuración fiscal, etc.

    :param str api_host: Host de la API.
    :param str api_database: Base de datos de la API.
    :param str api_user: Usuario de la API.
    :param str api_password: Contraseña de la API.
    """

    def __init__(self, api_host: str, api_database: str, api_user: str, api_password: str):
        super().__init__(api_host, api_database, api_user, api_password)
        self.model = 'res.company'
