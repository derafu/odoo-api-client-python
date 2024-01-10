from ... import ApiBase

class SaleOrderLine(ApiBase):
    """
    Clase para interactuar con las líneas de pedido de venta en Odoo a través de la API.

    Esta clase extiende `ApiBase`, proporcionando funcionalidades específicas para operar con el modelo `sale.order.line` en Odoo. Se utiliza para gestionar las líneas de detalle de los pedidos de venta, incluyendo productos, cantidades, precios y otros datos relacionados con los artículos específicos dentro de un pedido de venta.

    :param str api_host: Host de la API. Se obtiene de la clase base.
    :param str api_database: Base de datos de la API. Se obtiene de la clase base.
    :param str api_user: Usuario de la API. Se obtiene de la clase base.
    :param str api_password: Contraseña de la API. Se obtiene de la clase base.
    """

    def __init__(self, api_host: str, api_database: str, api_user: str, api_password: str):
        super().__init__(api_host, api_database, api_user, api_password)
        self.model = 'sale.order.line'
