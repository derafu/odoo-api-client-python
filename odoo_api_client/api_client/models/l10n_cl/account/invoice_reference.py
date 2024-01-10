from .... import ApiBase

class L10nClAccountInoiceReference(ApiBase):
    """
    Clase para interactuar con las referencias de factura de la localización chilena (L10n Chile) en Odoo a través de la API.

    Esta clase extiende `ApiBase`, proporcionando funcionalidades específicas para operar con el modelo `l10n_cl.account.invoice.reference` en Odoo.
    Se utiliza para gestionar las referencias asociadas a las facturas en el contexto de la localización contable de Chile.
    Esto incluye la administración de datos como referencias de documentos, códigos de referencia, razones de referencia, entre otros elementos
    relacionados con las facturas en Chile.

    :param str api_host: Host de la API. Se obtiene de la clase base.
    :param str api_database: Base de datos de la API. Se obtiene de la clase base.
    :param str api_user: Usuario de la API. Se obtiene de la clase base.
    :param str api_password: Contraseña de la API. Se obtiene de la clase base.
    """

    def __init__(self, api_host: str, api_database: str, api_user: str, api_password: str):
        super().__init__(api_host, api_database, api_user, api_password)
        self.model = 'l10n_cl.account.invoice.reference'
