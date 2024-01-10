from .... import ApiBase


class L10nLatamIdentificationType(ApiBase):
    """
    Clase para interactuar con los tipos de identificación LATAM en Odoo a través de la API.

    Esta clase extiende `ApiBase`, proporcionando funcionalidades específicas para operar con el modelo `l10n_latam.identification.type` en Odoo.
    Se utiliza para gestionar los tipos de identificación personal o empresarial usados en los países de América Latina.

    :param str api_host: Host de la API.
    :param str api_database: Base de datos de la API.
    :param str api_user: Usuario de la API.
    :param str api_password: Contraseña de la API.
    """

    def __init__(self, api_host: str, api_database: str, api_user: str, api_password: str):
        super().__init__(api_host, api_database, api_user, api_password)
        self.model = 'l10n_latam.identification.type'
