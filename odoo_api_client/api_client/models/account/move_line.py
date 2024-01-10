from ... import ApiBase

class AccountMoveLine(ApiBase):
    """
    Clase para interactuar con las líneas de movimientos contables en Odoo a través de la API.

    Esta clase hereda de `ApiBase`, utilizando su funcionalidad para conectar y operar con la API de Odoo.
    Está específicamente enfocada en el modelo `account.move.line`, que representa las líneas de los movimientos contables en Odoo.

    :param str api_host: Host de la API. Se obtiene de la clase base.
    :param str api_database: Base de datos de la API. Se obtiene de la clase base.
    :param str api_user: Usuario de la API. Se obtiene de la clase base.
    :param str api_password: Contraseña de la API. Se obtiene de la clase base.
    """

    def __init__(self, api_host, api_database, api_user, api_password):
        super().__init__(api_host, api_database, api_user, api_password)
        self.model = 'account.move.line'
