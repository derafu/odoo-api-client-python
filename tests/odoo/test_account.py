import unittest
from os import getenv
from odoo_api_client.api_client import ApiException
from odoo_api_client.api_client.models.account.move import AccountMove

class TestAccountMove(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.verbose = bool(int(getenv('TEST_ODOO_VERBOSE', 0)))
        api_host = getenv('ODOO_API_HOST', '').strip()
        api_database = getenv('ODOO_API_DATABASE', '').strip()
        api_user = getenv('ODOO_API_USER', '').strip()
        api_password = getenv('ODOO_API_PASSWORD', '').strip()
        cls.client = AccountMove(api_host, api_database, api_user, api_password)

    def test_get_account_move(self):
        account_move_id = getenv('TEST_ODOO_ACCOUNT_MOVE_ID', '').strip()
        try:
            account_move = self.client.get_account_move(account_move_id)
            if self.verbose:
                print('test_get_account_move(): Información ', account_move)
        except ApiException as e:
            self.fail(f"ApiException: {e}")

    def test_count_account_move(self):
        account_move_status = getenv('TEST_ODOO_ACCOUNT_MOVE_STATUS', 'posted').strip()
        try:
            listado = self.client.search_count([['state', '=', account_move_status]])
            if self.verbose:
                print('test_count_account_move(): Cantidad ', listado)
        except ApiException as e:
            self.fail(f"ApiException: {e}")