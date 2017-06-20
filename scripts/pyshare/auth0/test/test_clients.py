import unittest

from mock import Mock

from ..Clients import Clients, ClientDetail


class CreateKillListTest(unittest.TestCase):
    def test_remove_default_clients(self):
        default_clients = ['All Applications', 'NDLA Management Client', 'Default App']
        response_mock = Mock()
        response_mock.status_code = 200

        response_mock.json.return_value = [{"client_id": "***REMOVED***", "name": "Default App", "tenant": "ndla"},
                                           {"client_id": "***REMOVED***", "name": "Annen Client", "tenant": "ndla"},
                                           {"client_id": "BImmnt65uVg9g12mL6cwbgVdKhpessJ8", "name": "Annen App", "tenant": "ndla"},
                                           {"client_id": "EZoD4U2hXvBu5ckM20Cbw86AaTJSrROh", "name": "NDLA Management Client", "tenant": "ndla"},
                                           {"client_id": "7yUVDWtueScG9DB6Fmwyr7uoFuce0rRP", "name": "All Applications", "tenant": "ndla"}]

        auth0_mock = Mock()
        auth0_mock.get.return_value = response_mock
        clients = Clients(auth0_mock)
        clients.client_specification = ClientDetail("EtSpekketNavn")

        kill_list_names = [client.get('name') for client in clients._Clients__create_kill_list()]
        assert 'Annen App' in kill_list_names
        assert 'Annen Client' in kill_list_names
        for name in default_clients:
            assert not name in kill_list_names

    def test_remove_spec_client(self):
        response_mock = Mock()
        response_mock.status_code = 200

        response_mock.json.return_value = [{"client_id": "***REMOVED***", "name": "Default App", "tenant": "ndla"},
                                           {"client_id": "BImmnt65uVg9g12mL6cwbgVdKhpessJ8", "name": "Annen App", "tenant": "ndla"},
                                           {"client_id": "7yUVDWtueScG9DB6Fmwyr7uoFuce0rRP", "name": "EtSpekketNavn", "tenant": "ndla"}]

        auth0_mock = Mock()
        auth0_mock.get.return_value = response_mock
        clients = Clients(auth0_mock)
        clients.client_specification = ClientDetail("EtSpekketNavn")

        kill_list_names = [client.get('name') for client in clients._Clients__create_kill_list()]
        assert 'Annen App' in kill_list_names
        assert not 'EtSpekketNavn' in kill_list_names
