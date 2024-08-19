#
# Odoo: Cliente de API en Python.
# Copyright (C) Dinn Odoo <https://www.dinnodoo.com>
#

from ... import ApiBase
from .contact import MailingContact


class MailingSubscription(ApiBase):
    """
    Clase para gestionar las suscripciones de contactos a listas de correo en Odoo a través de la API.

    Esta clase extiende `ApiBase`, proporcionando funcionalidades específicas para interactuar con el modelo `mailing.subscription` en Odoo.
    Permite crear, leer, actualizar y eliminar suscripciones, así como gestionar el estado de los contactos en listas de correo.

    La clase facilita la administración de suscripciones de contactos a listas de mailing, permitiendo agregar o remover contactos a campañas de marketing específicas,
    y gestionar el estado de su suscripción (activo, inactivo, cancelado, etc.).

    :param str api_host: Host de la API. Se obtiene de la clase base.
    :param str api_database: Base de datos de la API. Se obtiene de la clase base.
    :param str api_user: Usuario de la API. Se obtiene de la clase base.
    :param str api_password: Contraseña de la API. Se obtiene de la clase base.
    """

    model = 'mailing.subscription'

    @property
    def mailing_contact(self):
        """
        Proporciona acceso al modelo `mailing.contact` para interactuar con los contactos de mailing.

        :return: Instancia de MailingContact para gestionar los contactos.
        :rtype: MailingContact
        """
        if not hasattr(self, '_mailing_contact'):
            self._mailing_contact = MailingContact(self.client.api_host, self.client.api_database, self.client.api_user, self.client.api_password)
        return self._mailing_contact

    def add_to_mailing(self, name, email, list_id, company_name = None):
        """
        Añade un contacto a una lista de mailing. Si el contacto no existe, se crea. Si ya está en la lista, no se duplica la suscripción.

        :param str name: Nombre del contacto.
        :param str email: Correo electrónico del contacto.
        :param int list_id: ID de la lista de correo a la que se agregará el contacto.
        :param str company_name: (Opcional) Nombre de la empresa del contacto.
        """
        # Crear o buscar contacto en `mailing.contact`.
        contact_data = {
            'name': name,
            'email': email
        }
        contacts = []
        if company_name:
            contact_data['company_name'] = company_name
        # Buscar el contacto por su correo electrónico.
        contacts = self.mailing_contact.search_read([['email', '=', contact_data['email']]], action_data = {
            'fields': [
                'id',
            ],
        })
        # Si no existe, se crea.
        if len(contacts) == 0:
            contacts.append({
                 'id': self.mailing_contact.create([contact_data])
            })
        # Crear la suscripción si no existe.
        for contact in contacts:
            subscription_data = {
                'list_id': int(list_id),
                'contact_id': int(contact['id'])
            }
            subscription_ids = self.search([['list_id', '=', subscription_data['list_id']], ['contact_id', '=', subscription_data['contact_id']]])
            if len(subscription_ids) == 0:
                self.create([subscription_data])
