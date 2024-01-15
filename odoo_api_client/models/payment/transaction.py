#
# Odoo: Cliente de API en Python.
# Copyright (C) Dinn Odoo <https://www.dinnodoo.com>
#

from ... import ApiBase

class PaymentTransaction(ApiBase):
    """
    Clase para interactuar con las transacciones de pago en Odoo a través de la API.

    Esta clase extiende `ApiBase`, proporcionando funcionalidades específicas para trabajar con el modelo
    `payment.transaction` en Odoo. Se utiliza principalmente para gestionar y acceder a la información
    relacionada con las transacciones de pago, como pagos en línea, estado de las transacciones, montos,
    monedas, y más.

    :param str api_host: Host de la API.
    :param str api_database: Base de datos de la API.
    :param str api_user: Usuario de la API.
    :param str api_password: Contraseña de la API.
    """

    model = 'payment.transaction'
