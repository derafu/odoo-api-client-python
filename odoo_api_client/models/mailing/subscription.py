#
# Odoo: Cliente de API en Python.
# Copyright (C) Dinn Odoo <https://www.dinnodoo.com>
#

"""Módulo para gestionar suscripciones de mailing en Odoo."""

from typing import TypedDict

from ... import (
    ApiBase,
    ApiException,
    OdooParam,
    OdooValue,
    many2one_id,
    many2one_name,
    record_id,
)
from .contact import MailingContact
from .optout import MailingSubscriptionOptout


class MailingListContact(TypedDict):

    """
    Contacto suscrito a una lista de mailing.

    Los campos que vienen directo de Odoo mantienen su valor, por lo
    que un campo vacío es ``False``.
    """

    subscription_id: int
    contact_id: int
    name: OdooValue
    email: OdooValue
    company_name: OdooValue
    opt_out: OdooValue
    opt_out_reason_id: int | None
    opt_out_reason_name: str | None
    subscribed_at: OdooValue
    unsubscribed_at: OdooValue


class ContactSubscription(TypedDict):

    """
    Suscripción de un contacto a una lista de mailing.

    Los campos que vienen directo de Odoo mantienen su valor, por lo
    que un campo vacío es ``False``.
    """

    subscription_id: int
    list_id: int | None
    list_name: str | None
    opt_out: OdooValue
    opt_out_reason_id: int | None
    opt_out_reason_name: str | None
    subscribed_at: OdooValue
    unsubscribed_at: OdooValue


class MailingSubscription(ApiBase):

    """
    Clase para gestionar suscripciones a listas de mailing.

    Esta clase extiende `ApiBase`, proporcionando funcionalidades
    específicas para interactuar con el modelo `mailing.subscription`
    en Odoo. Permite crear, leer, actualizar y eliminar suscripciones,
    así como gestionar el estado de los contactos en listas de correo.

    La clase facilita la administración de suscripciones de contactos
    a listas de mailing, permitiendo agregar o remover contactos a
    campañas de marketing específicas, y gestionar el estado de su
    suscripción (activo, inactivo, cancelado, etc.).

    :param str api_host: Host de la API. Se obtiene de la clase base.
    :param str api_database: Base de datos de la API. Se obtiene de
        la clase base.
    :param str api_user: Usuario de la API. Se obtiene de la clase
        base.
    :param str api_password: Contraseña de la API. Se obtiene de la
        clase base.
    """

    model = 'mailing.subscription'

    @property
    def mailing_contact(self) -> MailingContact:
        """
        Proporciona acceso al modelo mailing.contact.

        Permite interactuar con los contactos de mailing.

        :return: Instancia de MailingContact para gestionar los
            contactos.
        :rtype: MailingContact
        """
        if not hasattr(self, '_mailing_contact'):
            self._mailing_contact = MailingContact(
                self.client.api_host,
                self.client.api_database,
                self.client.api_user,
                self.client.api_password,
            )
        return self._mailing_contact

    @property
    def optout_reasons(self) -> MailingSubscriptionOptout:
        """
        Proporciona acceso al modelo mailing.subscription.optout.

        Permite obtener los motivos de exclusión disponibles.

        :return: Instancia de MailingSubscriptionOptout para gestionar
            los motivos de exclusión.
        :rtype: MailingSubscriptionOptout
        """
        if not hasattr(self, '_optout_reasons'):
            self._optout_reasons = MailingSubscriptionOptout(
                self.client.api_host,
                self.client.api_database,
                self.client.api_user,
                self.client.api_password,
            )
        return self._optout_reasons

    def add_to_mailing(
        self,
        name: str,
        email: str,
        list_id: int,
        company_name: str | None = None,
    ) -> None:
        """
        Añade un contacto a una lista de mailing.

        Si el contacto no existe, se crea. Si ya está en la lista, no
        se duplica la suscripción.

        :param str name: Nombre del contacto.
        :param str email: Correo electrónico del contacto.
        :param int list_id: ID de la lista de correo a la que se
            agregará el contacto.
        :param str company_name: (Opcional) Nombre de la empresa del
            contacto.
        """
        # Crear o buscar contacto en `mailing.contact`.
        contact_data = {'name': name, 'email': email}
        if company_name:
            contact_data['company_name'] = company_name
        # Buscar el contacto por su correo electrónico.
        contacts = self.mailing_contact.search_read(
            [['email', '=', contact_data['email']]],
            action_data={
                'fields': [
                    'id',
                ],
            },
        )
        # Si no existe, se crea.
        if len(contacts) == 0:
            contacts.append(
                {'id': self.mailing_contact.create([contact_data])}
            )
        # Crear la suscripción si no existe.
        for contact in contacts:
            subscription_data = {
                'list_id': int(list_id),
                'contact_id': record_id(contact),
            }
            subscription_ids = self.search(
                [
                    ['list_id', '=', subscription_data['list_id']],
                    ['contact_id', '=', subscription_data['contact_id']],
                ]
            )
            if len(subscription_ids) == 0:
                self.create([subscription_data])

    def remove_from_mailing(
        self,
        email: str,
        list_id: int,
        opt_out: bool = True,
        opt_out_reason: int | str | None = None,
    ) -> bool:
        """
        Da de baja un contacto de una lista de mailing.

        Este método busca el contacto por su correo electrónico y su
        suscripción a la lista especificada. Dependiendo del parámetro
        `opt_out`, puede marcar la suscripción como opt_out (por
        defecto) o eliminarla completamente. Opcionalmente, permite
        especificar un motivo de exclusión.

        :param str email: Correo electrónico del contacto a dar de
            baja.
        :param int list_id: ID de la lista de correo de la cual se
            dará de baja el contacto.
        :param bool opt_out: Si es True, marca la suscripción como
            opt_out (mantiene el historial). Si es False, elimina la
            suscripción completamente. Por defecto es True.
        :param opt_out_reason: (Opcional) Motivo de exclusión. Puede
            ser un int (ID del motivo) o str (nombre del motivo para
            buscar). Si es string, busca el motivo por nombre y usa el
            primero que encuentre. Nota: En Odoo 18, primero debes
            crear los motivos en Configuración > Email Marketing >
            Motivos de exclusión.
        :type opt_out_reason: int or str or None
        :return: True si se realizó la baja exitosamente.
        :rtype: bool
        :raises ApiException: Si el contacto no existe o si no tiene
            una suscripción en la lista especificada.
        """
        # Buscar el contacto por su correo electrónico.
        contacts = self.mailing_contact.search_read(
            [['email', '=', email]], action_data={'fields': ['id']}
        )
        # Si no existe el contacto, lanzar excepción.
        if len(contacts) == 0:
            raise ApiException(
                'El correo electrónico no está registrado en nuestro sistema'
            )
        # Buscar la suscripción del contacto a la lista.
        contact_id = record_id(contacts[0])
        subscription_ids = self.search(
            [['list_id', '=', int(list_id)], ['contact_id', '=', contact_id]]
        )
        # Si no existe la suscripción, lanzar excepción.
        if len(subscription_ids) == 0:
            raise ApiException(
                'Este correo no tiene una suscripción activa en esta lista'
            )
        # Dar de baja según el parámetro opt_out.
        if opt_out:
            # Preparar datos para actualizar la suscripción.
            update_data: dict[str, OdooParam] = {'opt_out': True}
            # Agregar motivo de exclusión si se especifica.
            if opt_out_reason is not None:
                reason_id = None
                # Si es un string, buscar el motivo por nombre.
                if isinstance(opt_out_reason, str):
                    reasons = self.optout_reasons.find_by_name(opt_out_reason)
                    if reasons:
                        reason_id = record_id(reasons[0])
                else:
                    # Si es un número, usarlo directamente.
                    reason_id = int(opt_out_reason)
                # Agregar el ID del motivo si se encontró.
                if reason_id is not None:
                    update_data['opt_out_reason_id'] = reason_id
            # Marcar como opt_out con los datos adicionales.
            self.write(subscription_ids, update_data)
        else:
            # Eliminar la suscripción completamente.
            self.unlink(subscription_ids)
        return True

    def reactivate_subscription(self, email: str, list_id: int) -> bool:
        """
        Reactiva una suscripción desactivada de un contacto.

        Este método busca el contacto por su correo electrónico y su
        suscripción a la lista especificada. Si la suscripción existe,
        la reactiva estableciendo opt_out a False y limpiando la fecha
        de baja y el motivo de exclusión.

        :param str email: Correo electrónico del contacto a reactivar.
        :param int list_id: ID de la lista de correo en la cual se
            reactivará la suscripción del contacto.
        :return: True si la suscripción fue reactivada exitosamente.
        :rtype: bool
        :raises ApiException: Si el contacto no existe o si no tiene
            una suscripción en la lista especificada.
        """
        # Buscar el contacto por su correo electrónico.
        contacts = self.mailing_contact.search_read(
            [['email', '=', email]], action_data={'fields': ['id', 'name']}
        )
        # Si no existe el contacto, lanzar excepción.
        if len(contacts) == 0:
            raise ApiException(
                'El correo electrónico no está registrado en nuestro sistema'
            )
        # Buscar la suscripción del contacto a la lista.
        contact_id = record_id(contacts[0])
        subscription_ids = self.search(
            [['list_id', '=', int(list_id)], ['contact_id', '=', contact_id]]
        )
        # Si no existe la suscripción, lanzar excepción.
        if len(subscription_ids) == 0:
            raise ApiException(
                'Este correo no tiene una suscripción en esta lista. '
                'Por favor, suscríbete primero.'
            )
        # Si existe la suscripción, reactivarla.
        update_data = {
            'opt_out': False,
            'opt_out_datetime': False,
            'opt_out_reason_id': False,
        }
        self.write(subscription_ids, update_data)
        return True

    def is_subscription_active(self, email: str, list_id: int) -> bool:
        """
        Verifica si un contacto tiene una suscripción activa en una lista.

        Este método busca el contacto por su correo electrónico y verifica
        si tiene una suscripción activa (no marcada como opt_out) en la
        lista especificada.

        :param str email: Correo electrónico del contacto a verificar.
        :param int list_id: ID de la lista de correo a verificar.
        :return: True si la suscripción está activa (opt_out=False),
            False si está dada de baja.
        :rtype: bool
        :raises ApiException: Si el contacto no existe o si no tiene una
            suscripción en la lista especificada.
        """
        # Buscar el contacto por su correo electrónico.
        contacts = self.mailing_contact.search_read(
            [['email', '=', email]], action_data={'fields': ['id']}
        )
        # Si no existe el contacto, lanzar excepción.
        if len(contacts) == 0:
            raise ApiException(
                'Este correo no tiene una suscripción en esta lista. '
                'Por favor, suscríbete primero.'
            )
        # Buscar la suscripción del contacto a la lista.
        contact_id = record_id(contacts[0])
        subscriptions = self.search_read(
            [
                ['list_id', '=', int(list_id)],
                ['contact_id', '=', contact_id],
            ],
            action_data={'fields': ['id', 'opt_out']},
        )
        # Si no existe la suscripción, lanzar excepción.
        if len(subscriptions) == 0:
            raise ApiException('No se encontró la suscripción en esta lista')
        # Verificar si la suscripción está activa (opt_out=False).
        return not subscriptions[0].get('opt_out', False)

    def get_emails_from_list(
        self, list_id: int, include_opted_out: bool = False
    ) -> list[MailingListContact]:
        """
        Obtiene todos los correos electrónicos de una lista de mailing.

        Este método retorna todos los contactos suscritos a una lista
        específica, con información detallada de cada contacto y su
        estado de suscripción.

        :param int list_id: ID de la lista de correo de la cual obtener
            los contactos.
        :param bool include_opted_out: Si es True, incluye también los
            contactos con suscripciones marcadas como opt_out (dados de
            baja). Por defecto es False (solo contactos con suscripción
            activa).
        :return: Lista de diccionarios con información de los contactos.
            Cada diccionario contiene: 'subscription_id', 'contact_id',
            'name', 'email', 'company_name', 'opt_out',
            'opt_out_reason_id', 'opt_out_reason_name', 'subscribed_at',
            'unsubscribed_at'.
            Retorna lista vacía si la lista no tiene contactos.
        :rtype: list[MailingListContact]
        """
        # Construir el dominio de búsqueda.
        domain: list[list[OdooParam]] = [['list_id', '=', int(list_id)]]
        # Si no se incluyen opt_out, filtrar solo activos.
        if not include_opted_out:
            domain.append(['opt_out', '=', False])
        # Obtener las suscripciones con información del contacto.
        subscriptions = self.search_read(
            domain,
            action_data={
                'fields': [
                    'id',
                    'contact_id',
                    'opt_out',
                    'opt_out_reason_id',
                    'create_date',
                    'opt_out_datetime',
                ]
            },
        )
        # Formatear el resultado.
        result: list[MailingListContact] = []
        for sub in subscriptions:
            contact_id = many2one_id(sub['contact_id'])
            if contact_id is None:
                continue
            # Obtener información adicional del contacto.
            contact_data = self.mailing_contact.search_read(
                [['id', '=', contact_id]],
                action_data={'fields': ['name', 'email', 'company_name']},
            )
            # Si se encontró el contacto, agregarlo al resultado.
            if contact_data:
                contact = contact_data[0]
                # Extraer información del motivo de exclusión si existe.
                opt_out_reason = sub.get('opt_out_reason_id')
                result.append(
                    {
                        'subscription_id': record_id(sub),
                        'contact_id': contact_id,
                        'name': contact.get('name', ''),
                        'email': contact.get('email', ''),
                        'company_name': contact.get('company_name', ''),
                        'opt_out': sub.get('opt_out', False),
                        'opt_out_reason_id': many2one_id(opt_out_reason),
                        'opt_out_reason_name': many2one_name(opt_out_reason),
                        'subscribed_at': sub.get('create_date', None),
                        'unsubscribed_at': sub.get('opt_out_datetime', None),
                    }
                )
        return result

    def get_subscriptions_by_email(
        self, email: str, include_opted_out: bool = False
    ) -> list[ContactSubscription]:
        """
        Obtiene todas las listas de mailing de un contacto.

        Este método busca el contacto por su email y retorna todas las
        listas de correo a las que está suscrito, con información
        detallada de cada suscripción.

        :param str email: Correo electrónico del contacto a consultar.
        :param bool include_opted_out: Si es True, incluye también las
            suscripciones marcadas como opt_out (dados de baja). Por
            defecto es False (solo muestra suscripciones activas).
        :return: Lista de diccionarios con información de las
            suscripciones. Cada diccionario contiene:
            'subscription_id', 'list_id', 'list_name', 'opt_out',
            'opt_out_reason_id', 'opt_out_reason_name',
            'subscribed_at', 'unsubscribed_at'.
            Retorna lista vacía si no se encuentra el contacto o no
            tiene suscripciones.
        :rtype: list[ContactSubscription]
        """
        # Buscar el contacto por su correo electrónico.
        contacts = self.mailing_contact.search_read(
            [['email', '=', email]], action_data={'fields': ['id']}
        )
        # Si no existe el contacto, retornar lista vacía.
        if len(contacts) == 0:
            return []
        # Buscar todas las suscripciones del contacto.
        contact_id = record_id(contacts[0])
        domain: list[list[OdooParam]] = [['contact_id', '=', contact_id]]
        # Si no se incluyen opt_out, filtrar solo activos.
        if not include_opted_out:
            domain.append(['opt_out', '=', False])
        # Obtener las suscripciones con información de la lista.
        subscriptions = self.search_read(
            domain,
            action_data={
                'fields': [
                    'id',
                    'list_id',
                    'opt_out',
                    'opt_out_reason_id',
                    'create_date',
                    'opt_out_datetime',
                ]
            },
        )
        # Formatear el resultado.
        result: list[ContactSubscription] = []
        for sub in subscriptions:
            # Extraer información de la lista y del motivo de exclusión.
            mailing_list = sub['list_id']
            opt_out_reason = sub.get('opt_out_reason_id')
            result.append(
                {
                    'subscription_id': record_id(sub),
                    'list_id': many2one_id(mailing_list),
                    'list_name': many2one_name(mailing_list),
                    'opt_out': sub.get('opt_out', False),
                    'opt_out_reason_id': many2one_id(opt_out_reason),
                    'opt_out_reason_name': many2one_name(opt_out_reason),
                    'subscribed_at': sub.get('create_date', None),
                    'unsubscribed_at': sub.get('opt_out_datetime', None),
                }
            )
        return result
