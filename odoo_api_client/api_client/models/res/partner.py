from ... import ApiBase

class ResPartner(ApiBase):
    """
    Clase para interactuar con los socios comerciales (clientes, proveedores) en Odoo a través de la API.

    Extiende `ApiBase`, proporcionando funcionalidades para trabajar con el modelo `res.partner`.
    Se utiliza para gestionar información de los socios comerciales, incluyendo nombres, contactos, direcciones y datos fiscales.

    :param str api_host: Host de la API.
    :param str api_database: Base de datos de la API.
    :param str api_user: Usuario de la API.
    :param str api_password: Contraseña de la API.
    """

    def __init__(self, api_host: str, api_database: str, api_user: str, api_password: str):
        super().__init__(api_host, api_database, api_user, api_password)
        self.model = 'res.partner'
