"""Module for managing mailing subscriptions in Odoo."""

from typing import TypedDict

from ... import (
    ApiBase,
    OdooApiError,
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
    Contact subscribed to a mailing list.

    Fields that come straight from Odoo keep their value, so an empty
    field is ``False``.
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
    Subscription of a contact to a mailing list.

    Fields that come straight from Odoo keep their value, so an empty
    field is ``False``.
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
    Client for managing mailing list subscriptions.

    This class extends `ApiBase`, providing functionality specific to
    the `mailing.subscription` model in Odoo. It allows creating,
    reading, updating and deleting subscriptions, as well as managing
    the status of contacts in mailing lists.

    The class makes it easier to administer contact subscriptions to
    mailing lists, allowing contacts to be added to or removed from
    specific marketing campaigns, and managing their subscription
    status (active, inactive, cancelled, etc.).

    :param str api_host: API host. Inherited from the base class.
    :param str api_database: API database. Inherited from the base
        class.
    :param str api_user: API user. Inherited from the base class.
    :param str api_password: API password. Inherited from the base
        class.
    """

    model = 'mailing.subscription'

    @property
    def mailing_contact(self) -> MailingContact:
        """
        Provide access to the mailing.contact model.

        Allows working with mailing contacts.

        :return: MailingContact instance for managing contacts.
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
        Provide access to the mailing.subscription.optout model.

        Allows retrieving the available opt-out reasons.

        :return: MailingSubscriptionOptout instance for managing the
            opt-out reasons.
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
        Add a contact to a mailing list.

        If the contact does not exist, it is created. If it is already
        on the list, the subscription is not duplicated.

        :param str name: Contact name.
        :param str email: Contact email address.
        :param int list_id: ID of the mailing list the contact will be
            added to.
        :param str company_name: (Optional) Name of the contact's
            company.
        """
        # Create or find the contact in `mailing.contact`.
        contact_data = {'name': name, 'email': email}
        if company_name:
            contact_data['company_name'] = company_name
        # Find the contact by email address.
        contacts = self.mailing_contact.search_read(
            [['email', '=', contact_data['email']]],
            action_data={
                'fields': [
                    'id',
                ],
            },
        )
        # If it does not exist, create it.
        if len(contacts) == 0:
            contacts.append(
                {'id': self.mailing_contact.create([contact_data])}
            )
        # Create the subscription if it does not exist.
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
        *,
        opt_out: bool = True,
        opt_out_reason: int | str | None = None,
    ) -> bool:
        """
        Unsubscribe a contact from a mailing list.

        This method finds the contact by email address and its
        subscription to the given list. Depending on the `opt_out`
        parameter, it either marks the subscription as opt_out (the
        default) or deletes it entirely. Optionally, an opt-out reason
        can be given.

        :param str email: Email address of the contact to unsubscribe.
        :param int list_id: ID of the mailing list the contact will be
            unsubscribed from.
        :param bool opt_out: If True, mark the subscription as opt_out
            (keeps the history). If False, delete the subscription
            entirely. Defaults to True. Keyword-only.
        :param opt_out_reason: (Optional) Opt-out reason. It can be an
            int (reason ID) or a str (reason name to search for). If it
            is a string, the reason is searched by name and the first
            match is used. Note: in Odoo 18 you must first create the
            reasons under Configuration > Email Marketing > Opt-out
            reasons.
        :type opt_out_reason: int or str or None
        :return: True if the contact was unsubscribed successfully.
        :rtype: bool
        :raises OdooApiError: If the contact does not exist or has no
            subscription to the given list.
        """
        # Find the contact by email address.
        contacts = self.mailing_contact.search_read(
            [['email', '=', email]], action_data={'fields': ['id']}
        )
        # If the contact does not exist, raise an exception.
        if len(contacts) == 0:
            raise OdooApiError(
                'El correo electrónico no está registrado en nuestro sistema'
            )
        # Find the contact's subscription to the list.
        contact_id = record_id(contacts[0])
        subscription_ids = self.search(
            [['list_id', '=', int(list_id)], ['contact_id', '=', contact_id]]
        )
        # If the subscription does not exist, raise an exception.
        if len(subscription_ids) == 0:
            raise OdooApiError(
                'Este correo no tiene una suscripción activa en esta lista'
            )
        # Unsubscribe according to the opt_out parameter.
        if opt_out:
            # Prepare the data to update the subscription.
            update_data: dict[str, OdooParam] = {'opt_out': True}
            # Add the opt-out reason if one was given.
            if opt_out_reason is not None:
                reason_id = None
                # If it is a string, search for the reason by name.
                if isinstance(opt_out_reason, str):
                    reasons = self.optout_reasons.find_by_name(opt_out_reason)
                    if reasons:
                        reason_id = record_id(reasons[0])
                else:
                    # If it is a number, use it directly.
                    reason_id = int(opt_out_reason)
                # Add the reason ID if one was found.
                if reason_id is not None:
                    update_data['opt_out_reason_id'] = reason_id
            # Mark as opt_out with the additional data.
            self.write(subscription_ids, update_data)
        else:
            # Delete the subscription entirely.
            self.unlink(subscription_ids)
        return True

    def reactivate_subscription(self, email: str, list_id: int) -> bool:
        """
        Reactivate a contact's deactivated subscription.

        This method finds the contact by email address and its
        subscription to the given list. If the subscription exists, it
        is reactivated by setting opt_out to False and clearing the
        opt-out date and the opt-out reason.

        :param str email: Email address of the contact to reactivate.
        :param int list_id: ID of the mailing list in which the
            contact's subscription will be reactivated.
        :return: True if the subscription was reactivated successfully.
        :rtype: bool
        :raises OdooApiError: If the contact does not exist or has no
            subscription to the given list.
        """
        # Find the contact by email address.
        contacts = self.mailing_contact.search_read(
            [['email', '=', email]], action_data={'fields': ['id', 'name']}
        )
        # If the contact does not exist, raise an exception.
        if len(contacts) == 0:
            raise OdooApiError(
                'El correo electrónico no está registrado en nuestro sistema'
            )
        # Find the contact's subscription to the list.
        contact_id = record_id(contacts[0])
        subscription_ids = self.search(
            [['list_id', '=', int(list_id)], ['contact_id', '=', contact_id]]
        )
        # If the subscription does not exist, raise an exception.
        if len(subscription_ids) == 0:
            raise OdooApiError(
                'Este correo no tiene una suscripción en esta lista. '
                'Por favor, suscríbete primero.'
            )
        # If the subscription exists, reactivate it.
        update_data = {
            'opt_out': False,
            'opt_out_datetime': False,
            'opt_out_reason_id': False,
        }
        self.write(subscription_ids, update_data)
        return True

    def is_subscription_active(self, email: str, list_id: int) -> bool:
        """
        Check whether a contact has an active subscription to a list.

        This method finds the contact by email address and checks
        whether it has an active subscription (not marked as opt_out)
        to the given list.

        :param str email: Email address of the contact to check.
        :param int list_id: ID of the mailing list to check.
        :return: True if the subscription is active (opt_out=False),
            False if it has been opted out.
        :rtype: bool
        :raises OdooApiError: If the contact does not exist or has no
            subscription to the given list.
        """
        # Find the contact by email address.
        contacts = self.mailing_contact.search_read(
            [['email', '=', email]], action_data={'fields': ['id']}
        )
        # If the contact does not exist, raise an exception.
        if len(contacts) == 0:
            raise OdooApiError(
                'Este correo no tiene una suscripción en esta lista. '
                'Por favor, suscríbete primero.'
            )
        # Find the contact's subscription to the list.
        contact_id = record_id(contacts[0])
        subscriptions = self.search_read(
            [
                ['list_id', '=', int(list_id)],
                ['contact_id', '=', contact_id],
            ],
            action_data={'fields': ['id', 'opt_out']},
        )
        # If the subscription does not exist, raise an exception.
        if len(subscriptions) == 0:
            raise OdooApiError('No se encontró la suscripción en esta lista')
        # Check whether the subscription is active (opt_out=False).
        return not subscriptions[0].get('opt_out', False)

    def get_emails_from_list(
        self, list_id: int, *, include_opted_out: bool = False
    ) -> list[MailingListContact]:
        """
        Get all email addresses from a mailing list.

        This method returns every contact subscribed to a specific
        list, with detailed information about each contact and its
        subscription status.

        :param int list_id: ID of the mailing list to get the contacts
            from.
        :param bool include_opted_out: If True, also include contacts
            whose subscriptions are marked as opt_out (unsubscribed).
            Defaults to False (only contacts with an active
            subscription). Keyword-only.
        :return: List of dictionaries with the contacts' information.
            Each dictionary contains: 'subscription_id', 'contact_id',
            'name', 'email', 'company_name', 'opt_out',
            'opt_out_reason_id', 'opt_out_reason_name', 'subscribed_at',
            'unsubscribed_at'.
            Returns an empty list if the list has no contacts.
        :rtype: list[MailingListContact]
        """
        # Build the search domain.
        domain: list[list[OdooParam]] = [['list_id', '=', int(list_id)]]
        # If opted-out subscriptions are excluded, keep only active ones.
        if not include_opted_out:
            domain.append(['opt_out', '=', False])
        # Get the subscriptions with the contact information.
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
        # Format the result.
        result: list[MailingListContact] = []
        for sub in subscriptions:
            contact_id = many2one_id(sub['contact_id'])
            if contact_id is None:
                continue
            # Get additional contact information.
            contact_data = self.mailing_contact.search_read(
                [['id', '=', contact_id]],
                action_data={'fields': ['name', 'email', 'company_name']},
            )
            # If the contact was found, add it to the result.
            if contact_data:
                contact = contact_data[0]
                # Extract the opt-out reason information, if any.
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
        self, email: str, *, include_opted_out: bool = False
    ) -> list[ContactSubscription]:
        """
        Get all mailing lists of a contact.

        This method finds the contact by email and returns every
        mailing list it is subscribed to, with detailed information
        about each subscription.

        :param str email: Email address of the contact to look up.
        :param bool include_opted_out: If True, also include
            subscriptions marked as opt_out (unsubscribed). Defaults to
            False (only active subscriptions are shown). Keyword-only.
        :return: List of dictionaries with the subscriptions'
            information. Each dictionary contains:
            'subscription_id', 'list_id', 'list_name', 'opt_out',
            'opt_out_reason_id', 'opt_out_reason_name',
            'subscribed_at', 'unsubscribed_at'.
            Returns an empty list if the contact is not found or has no
            subscriptions.
        :rtype: list[ContactSubscription]
        """
        # Find the contact by email address.
        contacts = self.mailing_contact.search_read(
            [['email', '=', email]], action_data={'fields': ['id']}
        )
        # If the contact does not exist, return an empty list.
        if len(contacts) == 0:
            return []
        # Find all the contact's subscriptions.
        contact_id = record_id(contacts[0])
        domain: list[list[OdooParam]] = [['contact_id', '=', contact_id]]
        # If opted-out subscriptions are excluded, keep only active ones.
        if not include_opted_out:
            domain.append(['opt_out', '=', False])
        # Get the subscriptions with the list information.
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
        # Format the result.
        result: list[ContactSubscription] = []
        for sub in subscriptions:
            # Extract the list and opt-out reason information.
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
