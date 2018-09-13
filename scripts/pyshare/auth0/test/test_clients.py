import os
import unittest

import pytest
from mock import Mock

from ..Clients import Clients, ClientDetail
from ....pyshare import ndla_settings as settings


def setup_response_mock():
    response_mock = Mock()
    response_mock.status_code = 200
    response_mock.json.return_value = [{"client_id": "***REMOVED***", "name": "Default App", "tenant": "ndla"},
                                       {"client_id": "BImmnt65uVg9g12mL6cwbgVdKhpessJ8", "name": "Annen App", "tenant": "ndla"},
                                       {"client_id": "7yUVDWtueScG9DB6Fmwyr7uoFuce0rRP", "name": "et_spekket_navn", "tenant": "ndla"}]
    return response_mock


def setup_client_specs():
    return [ClientDetail("et_spekket_navn",
                         "EnSpekketBeskrivelse",
                         "spa",
                         None,
                         600,
                         "RS256",
                         ["https://editorial-frontend.test.api.ndla.no/login/success",
                          "https://editorial-frontend.test.api.ndla.no/login/silent-callback"],
                         ["https://editorial-frontend.test.api.ndla.no/",
                          "https://editorial-frontend.staging.api.ndla.no/",
                          "https://editorial-frontend.api.ndla.no/"],
                         ["https://*.now.sh", "https://ndlano.github.io/frontend-packages"],
                         ["implicit", "refresh_token"],
                         "ndla_system",
                         ["read:rules", "delete:rules"]
                         )]


def setup_registered_client_grants():
    return [{"scope": [
        "read:rules",
        "delete:rules"
    ],
        "client_id": "EnClientId",
        "audience": "ndla_system"
    }]


class CreateKillListTest(unittest.TestCase):
    response_mock = None
    auth0_mock = None
    clients = None

    def setup_method(self, method):
        self.response_mock = setup_response_mock()
        self.auth0_mock = Mock()
        self.auth0_mock.get.return_value = self.response_mock

        self.clients = Clients(self.auth0_mock)
        self.clients.client_details = setup_client_specs()

    def test_remove_default_clients(self):
        default_clients = ['All Applications', 'Default App']

        self.response_mock.json.return_value = [{"client_id": "***REMOVED***", "name": "Default App", "tenant": "ndla"},
                                                {"client_id": "***REMOVED***", "name": "Annen Client", "tenant": "ndla"},
                                                {"client_id": "BImmnt65uVg9g12mL6cwbgVdKhpessJ8", "name": "Annen App", "tenant": "ndla"},
                                                {"client_id": "EZoD4U2hXvBu5ckM20Cbw86AaTJSrROh", "name": "NDLA Management Client", "tenant": "ndla"},
                                                {"client_id": "7yUVDWtueScG9DB6Fmwyr7uoFuce0rRP", "name": "All Applications", "tenant": "ndla"}]

        kill_list_names = [client.get('name') for client in self.clients._Clients__create_kill_list_clients()]
        assert 'Annen App' in kill_list_names
        assert 'Annen Client' in kill_list_names
        for name in default_clients:
            assert not name in kill_list_names

    def test_remove_spec_client(self):
        kill_list_names = [client.get('name') for client in self.clients._Clients__create_kill_list_clients()]
        assert 'Annen App' in kill_list_names
        assert not 'EtSpekketNavn' in kill_list_names

    def test_404_result_triggers_exception(self):
        self.response_mock.status_code = 404
        with pytest.raises(Exception):
            self.clients._Clients__create_kill_list_clients()


class ValidateClientNameTest(unittest.TestCase):
    clients = None

    def setup_method(self, method):
        self.clients = Clients(Mock())
        self.clients.client_details = setup_client_specs()

    def test_correct_name(self):
        # Tests that no exception is raised
        self.clients._Clients__validate_client_names()

    def test_no_blanks(self):
        self.clients.client_details[0].name = "forste navn"
        with pytest.raises(Exception):
            self.clients._Clients__validate_client_names()


class ClientCorrectTest(unittest.TestCase):
    response_mock = None
    auth0_mock = None
    clients = None
    client_specs = setup_client_specs()

    def setup_method(self, method):
        self.response_mock = setup_response_mock()
        self.auth0_mock = Mock()
        self.auth0_mock.get.return_value = self.response_mock

        self.clients = Clients(self.auth0_mock)
        self.clients.registered_clients = [{"name": "et_spekket_navn",
                                            "description": "EnSpekketBeskrivelse",
                                            "jwt_configuration": {
                                                "lifetime_in_seconds": 600,
                                                "alg": "RS256"},
                                            "app_type": "spa",
                                            "callbacks": [
                                                "https://editorial-frontend.test.api.ndla.no/login/success",
                                                "https://editorial-frontend.test.api.ndla.no/login/silent-callback"
                                            ],
                                            "allowed_logout_urls": [
                                                "https://editorial-frontend.test.api.ndla.no/",
                                                "https://editorial-frontend.staging.api.ndla.no/",
                                                "https://editorial-frontend.api.ndla.no/"
                                            ],
                                            "allowed_cors_origins": ["https://*.now.sh", "https://ndlano.github.io/frontend-packages"],
                                            "grant_types": ["implicit", "refresh_token"],
                                            "client_id": "EnClientId"
                                            }]

        self.clients.registered_client_grants = setup_registered_client_grants()

    def test_missing_client(self):
        self.clients.registered_clients = []
        assert not self.clients._Clients__client_correct(self.client_specs[0], True)

    def test_wrong_jwt_lifetime(self):
        self.clients.registered_clients[0]['jwt_configuration']['lifetime_in_seconds'] = 234600
        assert not self.clients._Clients__client_correct(self.client_specs[0], True)

    def test_wrong_jwt_alg(self):
        self.clients.registered_clients[0]['jwt_configuration']['alg'] = "tull"
        assert not self.clients._Clients__client_correct(self.client_specs[0], True)

    def test_wrong_app_type(self):
        self.clients.registered_clients[0]['app_type'] = "tull"
        assert not self.clients._Clients__client_correct(self.client_specs[0], True)

    def test_wrong_description(self):
        self.clients.registered_clients[0]['description'] = "tull"
        assert not self.clients._Clients__client_correct(self.client_specs[0], True)

    def test_wrong_callbacks(self):
        self.clients.registered_clients[0]['callbacks'] = ["tull1", "https://editorial-frontend.test.api.ndla.no/login/success"]
        assert not self.clients._Clients__client_correct(self.client_specs[0], True)

    def test_no_registered_callbacks(self):
        self.clients.registered_clients[0]['callbacks'] = None
        assert not self.clients._Clients__client_correct(self.client_specs[0], True)

    def test_no_specified_callbacks(self):
        client_specs = [ClientDetail("EtSpekketNavn",
                                     "EnSpekketBeskrivelse",
                                     "spa",
                                     None,
                                     600,
                                     "RS256",
                                     None,
                                     ["https://editorial-frontend.test.api.ndla.no/",
                                      "https://editorial-frontend.staging.api.ndla.no/",
                                      "https://editorial-frontend.api.ndla.no/"],
                                     ["https://*.now.sh", "https://ndlano.github.io/frontend-packages"],
                                     ["implicit",
                                      "refresh_token"],
                                     "ndla_system",
                                     ["read:rules",
                                      "delete:rules"]
                                     )]
        assert not self.clients._Clients__client_correct(client_specs[0], True)

    def test_wrong_allowed_logout_urls(self):
        self.clients.registered_clients[0]['allowed_logout_urls'] = ["tull1", "https://editorial-frontend.test.api.ndla.no/"]
        assert not self.clients._Clients__client_correct(self.client_specs[0], True)

    def test_no_registered_logout_urls(self):
        self.clients.registered_clients[0]['allowed_logout_urls'] = None
        assert not self.clients._Clients__client_correct(self.client_specs[0], True)

    def test_no_specified_logout_urls(self):
        client_specs = [ClientDetail("EtSpekketNavn",
                                     "EnSpekketBeskrivelse",
                                     "spa",
                                     None,
                                     600,
                                     "RS256",
                                     ["https://editorial-frontend.test.api.ndla.no/login/success",
                                      "https://editorial-frontend.test.api.ndla.no/login/silent-callback"],
                                     None,
                                     ["https://*.now.sh", "https://ndlano.github.io/frontend-packages"],
                                     ["implicit",
                                      "refresh_token"],
                                     "ndla_system",
                                     ["read:rules",
                                      "delete:rules"]
                                     )]
        assert not self.clients._Clients__client_correct(client_specs[0], True)

    def test_wrong_allowed_cors_origins(self):
        self.clients.registered_clients[0]['allowed_cors_origins'] = ["tull1", "https://ndlano.github.io/frontend-packages"]
        assert not self.clients._Clients__client_correct(self.client_specs[0], True)

    def test_no_registered_cors_origins(self):
        self.clients.registered_clients[0]['allowed_cors_origins'] = None
        assert not self.clients._Clients__client_correct(self.client_specs[0], True)

    def test_no_specified_cors_origins(self):
        client_specs = [ClientDetail("EtSpekketNavn",
                                     "EnSpekketBeskrivelse",
                                     "spa",
                                     None,
                                     600,
                                     "RS256",
                                     ["https://editorial-frontend.test.api.ndla.no/login/success",
                                      "https://editorial-frontend.test.api.ndla.no/login/silent-callback"],
                                     ["https://editorial-frontend.test.api.ndla.no/",
                                      "https://editorial-frontend.staging.api.ndla.no/",
                                      "https://editorial-frontend.api.ndla.no/"],
                                     None,
                                     ["implicit",
                                      "refresh_token"],
                                     "ndla_system",
                                     ["read:rules",
                                      "delete:rules"]
                                     )]
        assert not self.clients._Clients__client_correct(client_specs[0], True)

    def test_multiple_equal_callbacks_ok(self):
        self.clients.registered_clients[0]['callbacks'] = [
            "https://editorial-frontend.test.api.ndla.no/login/success",
            "https://editorial-frontend.test.api.ndla.no/login/success",
            "https://editorial-frontend.test.api.ndla.no/login/silent-callback"]
        assert self.clients._Clients__client_correct(self.client_specs[0], True)

    def test_multiple_equal_logout_urls_ok(self):
        self.clients.registered_clients[0]['allowed_logout_urls'] = [
            "https://editorial-frontend.test.api.ndla.no/",
            "https://editorial-frontend.staging.api.ndla.no/",
            "https://editorial-frontend.api.ndla.no/",
            "https://editorial-frontend.api.ndla.no/"
        ]
        assert self.clients._Clients__client_correct(self.client_specs[0], True)

    def test_wrong_grant_types(self):
        self.clients.registered_clients[0]['grant_types'] = ["tull1", "implicit"]
        assert not self.clients._Clients__client_correct(self.client_specs[0], True)

    def test_no_registered_grant_types(self):
        self.clients.registered_clients[0]['grant_types'] = None
        assert not self.clients._Clients__client_correct(self.client_specs[0], True)

    def test_no_specified_grant_types(self):
        client_specs = [ClientDetail("EtSpekketNavn",
                                     "EnSpekketBeskrivelse",
                                     "spa",
                                     None,
                                     600,
                                     "RS256",
                                     [
                                         "https://editorial-frontend.test.api.ndla.no/login/success",
                                         "https://editorial-frontend.test.api.ndla.no/login/silent-callback"
                                     ],
                                     ["https://editorial-frontend.test.api.ndla.no/",
                                      "https://editorial-frontend.staging.api.ndla.no/",
                                      "https://editorial-frontend.api.ndla.no/"],
                                     ["https://*.now.sh", "https://ndlano.github.io/frontend-packages"],
                                     None,
                                     "ndla_system",
                                     ["read:rules",
                                      "delete:rules"]
                                     )]
        assert not self.clients._Clients__client_correct(client_specs[0], True)

    def test_multiple_equal_grant_types_ok(self):
        self.clients.registered_clients[0]['grant_types'] = [
            "implicit",
            "implicit",
            "refresh_token"]
        assert self.clients._Clients__client_correct(self.client_specs[0], True)

    def test_wrong_grant_api(self):
        self.clients.registered_client_grants[0]['audience'] = "tull1"
        assert not self.clients._Clients__client_correct(self.client_specs[0], True)

    def test_no_registered_grant_api(self):
        self.clients.registered_client_grants[0]['audience'] = None
        assert not self.clients._Clients__client_correct(self.client_specs[0], True)

    def test_no_specified_grant_api(self):
        client_specs = [ClientDetail("EtSpekketNavn",
                                     "EnSpekketBeskrivelse",
                                     "spa",
                                     None,
                                     600,
                                     "RS256",
                                     [
                                         "https://editorial-frontend.test.api.ndla.no/login/success",
                                         "https://editorial-frontend.test.api.ndla.no/login/silent-callback"
                                     ],
                                     ["https://editorial-frontend.test.api.ndla.no/",
                                      "https://editorial-frontend.staging.api.ndla.no/",
                                      "https://editorial-frontend.api.ndla.no/"],
                                     ["https://*.now.sh", "https://ndlano.github.io/frontend-packages"],
                                     ["implicit",
                                      "refresh_token"],
                                     "ndla_system",
                                     None
                                     )]
        assert not self.clients._Clients__client_correct(client_specs[0], True)

    def test_wrong_grants(self):
        self.clients.registered_client_grants[0]['scope'] = ["tull1", "implicit"]
        assert not self.clients._Clients__client_correct(self.client_specs[0], True)

    def test_no_registered_grants(self):
        self.clients.registered_client_grants[0]['scope'] = None
        assert not self.clients._Clients__client_correct(self.client_specs[0], True)

    def test_no_specified_grants(self):
        client_specs = [ClientDetail("EtSpekketNavn",
                                     "EnSpekketBeskrivelse",
                                     "spa",
                                     None,
                                     600,
                                     "RS256",
                                     [
                                         "https://editorial-frontend.test.api.ndla.no/login/success",
                                         "https://editorial-frontend.test.api.ndla.no/login/silent-callback"
                                     ],
                                     ["https://editorial-frontend.test.api.ndla.no/",
                                      "https://editorial-frontend.staging.api.ndla.no/",
                                      "https://editorial-frontend.api.ndla.no/"],
                                     ["https://*.now.sh", "https://ndlano.github.io/frontend-packages"],
                                     ["implicit",
                                      "refresh_token"],
                                     "ndla_system",
                                     None
                                     )]
        assert not self.clients._Clients__client_correct(client_specs[0], True)


class ReadClientsFromSpecTest(unittest.TestCase):
    clients = None

    def setup_method(self, method):
        self.clients = Clients(Mock())

    def test_read_clients_from_spec(self):
        self.clients._Clients__read_clients_from_spec(os.path.join(settings.ndla_deploy_path, "scripts/pyshare/auth0/test/auth0-config-testfile.yml"))
        specs = self.clients.client_details
        assert len(specs) == 2
        assert specs[0].name == "test_management_client"
        assert specs[0].app_type == "non_interactive"
        assert specs[1].name == "NDLA"
        assert specs[1].app_type == "spa"
