from .... import ApiBase

class L10nLatamDocumentType(ApiBase):
    """
    Clase para interactuar con los tipos de documentos LATAM (América Latina) en Odoo a través de la API.

    Esta clase extiende `ApiBase`, proporcionando funcionalidades específicas para operar con el modelo `l10n_latam.document.type` en Odoo.
    Se utiliza para gestionar tipos de documentos relacionados con las localizaciones contables de países de América Latina, tales como tipos
    de facturas, notas de crédito, y otros documentos contables relevantes para la región.

    :param str api_host: Host de la API. Se obtiene de la clase base.
    :param str api_database: Base de datos de la API. Se obtiene de la clase base.
    :param str api_user: Usuario de la API. Se obtiene de la clase base.
    :param str api_password: Contraseña de la API. Se obtiene de la clase base.
    """

    def __init__(self, api_host: str, api_database: str, api_user: str, api_password: str):
        super().__init__(api_host, api_database, api_user, api_password)
        self.model = 'l10n_latam.document.type'
