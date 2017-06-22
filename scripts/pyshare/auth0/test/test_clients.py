import unittest

import pytest
from mock import Mock

from ..Clients import Clients, ClientDetail


class CreateKillListTest(unittest.TestCase):
    response_mock = None
    auth0_mock = None
    clients = None

    def setup_method(self, method):
        self.response_mock = Mock()
        self.response_mock.status_code = 200

        self.response_mock.json.return_value = [{"client_id": "***REMOVED***", "name": "Default App", "tenant": "ndla"},
                                                {"client_id": "BImmnt65uVg9g12mL6cwbgVdKhpessJ8", "name": "Annen App", "tenant": "ndla"},
                                                {"client_id": "7yUVDWtueScG9DB6Fmwyr7uoFuce0rRP", "name": "EtSpekketNavn", "tenant": "ndla"}]
        self.auth0_mock = Mock()
        self.auth0_mock.get.return_value = self.response_mock

        self.clients = Clients(self.auth0_mock)
        self.clients.client_specification = ClientDetail("EtSpekketNavn", "spa", 600, "RS256")

    def test_remove_default_clients(self):
        default_clients = ['All Applications', 'NDLA Management Client', 'Default App']

        self.response_mock.json.return_value = [{"client_id": "***REMOVED***", "name": "Default App", "tenant": "ndla"},
                                                {"client_id": "***REMOVED***", "name": "Annen Client", "tenant": "ndla"},
                                                {"client_id": "BImmnt65uVg9g12mL6cwbgVdKhpessJ8", "name": "Annen App", "tenant": "ndla"},
                                                {"client_id": "EZoD4U2hXvBu5ckM20Cbw86AaTJSrROh", "name": "NDLA Management Client", "tenant": "ndla"},
                                                {"client_id": "7yUVDWtueScG9DB6Fmwyr7uoFuce0rRP", "name": "All Applications", "tenant": "ndla"}]

        kill_list_names = [client.get('name') for client in self.clients._Clients__create_kill_list()]
        assert 'Annen App' in kill_list_names
        assert 'Annen Client' in kill_list_names
        for name in default_clients:
            assert not name in kill_list_names

    def test_remove_spec_client(self):
        kill_list_names = [client.get('name') for client in self.clients._Clients__create_kill_list()]
        assert 'Annen App' in kill_list_names
        assert not 'EtSpekketNavn' in kill_list_names

    def test_404_result_triggers_exception(self):
        self.response_mock.status_code = 404
        with pytest.raises(Exception):
            self.clients._Clients__create_kill_list()


class ClientCorrectTest(unittest.TestCase):
    response_mock = None
    auth0_mock = None
    clients = None

    def setup_method(self, method):
        self.response_mock = Mock()
        self.response_mock.status_code = 200

        self.response_mock.json.return_value = [{"client_id": "***REMOVED***", "name": "Default App", "tenant": "ndla"},
                                                {"client_id": "BImmnt65uVg9g12mL6cwbgVdKhpessJ8", "name": "Annen App", "tenant": "ndla"},
                                                {"client_id": "7yUVDWtueScG9DB6Fmwyr7uoFuce0rRP", "name": "EtSpekketNavn", "tenant": "ndla"}]
        self.auth0_mock = Mock()
        self.auth0_mock.get.return_value = self.response_mock

        self.clients = Clients(self.auth0_mock)
        self.clients.client_specification = ClientDetail("EtSpekketNavn", "spa", 600, "RS256")
        self.clients.registered_client = {"name": "EtSpekketNavn", "jwt_configuration": {"lifetime_in_seconds": 600, "alg": "RS256"}, "app_type": "spa"}

    def test_missing_client(self):
        self.clients.registered_client = None

        assert not self.clients._Clients__client_correct()

    def test_wrong_jwt_lifetime(self):
        self.clients.registered_client = {"name": "EtSpekketNavn", "jwt_configuration": {"lifetime_in_seconds": 234600, "alg": "RS256"}, "app_type": "spa"}

        assert not self.clients._Clients__client_correct()

    def test_wrong_jwt_alg(self):
        self.clients.registered_client = {"name": "EtSpekketNavn", "jwt_configuration": {"lifetime_in_seconds": 600, "alg": "tull"}, "app_type": "spa"}

        assert not self.clients._Clients__client_correct()

    def test_wrong_app_type(self):
        self.clients.registered_client = {"name": "EtSpekketNavn", "jwt_configuration": {"lifetime_in_seconds": 600, "alg": "RS256"}, "app_type": "tull"}

        assert not self.clients._Clients__client_correct()
