from ... import ApiBase

class ProductTemplate(ApiBase):
    """
    Clase para interactuar con las plantillas de productos en Odoo a través de la API.

    Esta clase extiende `ApiBase`, proporcionando funcionalidades específicas para operar con el modelo `product.template` en Odoo. Se utiliza para gestionar las plantillas de productos, que son los registros maestros para la creación de variantes de productos en Odoo. Las plantillas de productos contienen información como nombre del producto, descripción, precios, y otras configuraciones relevantes.

    :param str api_host: Host de la API. Se obtiene de la clase base.
    :param str api_database: Base de datos de la API. Se obtiene de la clase base.
    :param str api_user: Usuario de la API. Se obtiene de la clase base.
    :param str api_password: Contraseña de la API. Se obtiene de la clase base.
    """

    def __init__(self, api_host: str, api_database: str, api_user: str, api_password: str):
        super().__init__(api_host, api_database, api_user, api_password)
        self.model = 'product.template'
