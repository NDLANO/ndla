import os
import unittest

import pytest
from mock import Mock

from ..APIs import APIs, APIDetail
from ....pyshare import ndla_settings as settings


def setup_response_mock():
    response_mock = Mock()
    response_mock.status_code = 200
    response_mock.json.return_value = [
        {
            "name": "Auth0 Management API",
            "identifier": "https://ndla.eu.auth0.com/api/v2/",
        },
        {"name": "EtAnnetNavn", "identifier": "EnAnnenIdentifier"},
        {"name": "EtSpekketNavn", "identifier": "EnSpekketIdentifier"},
    ]
    return response_mock


def setup_api_specs():
    return [APIDetail("EtSpekketNavn", "EnSpekketIdentifier")]


class CreateKillListTest(unittest.TestCase):
    response_mock = None
    auth0_mock = None
    apis = None

    def setup_method(self, method):
        self.response_mock = setup_response_mock()
        self.auth0_mock = Mock()
        self.auth0_mock.get.return_value = self.response_mock

        self.apis = APIs(self.auth0_mock)
        self.api_specs = setup_api_specs()

    def test_remove_default_apis(self):
        default_apis = ["Auth0 Management API"]

        kill_list_names = [
            api.get("name") for api in self.apis._APIs__create_kill_list(self.api_specs)
        ]
        assert "EtAnnetNavn" in kill_list_names
        for name in default_apis:
            assert not name in kill_list_names

    def test_remove_spec_api(self):
        kill_list_names = [
            api.get("name") for api in self.apis._APIs__create_kill_list(self.api_specs)
        ]
        assert "EtAnnetNavn" in kill_list_names
        assert not "EtSpekketNavn" in kill_list_names

    def test_404_result_triggers_exception(self):
        self.response_mock.status_code = 404
        with pytest.raises(Exception):
            self.apis._APIs__create_kill_list(self.api_specs)


class APICorrectTest(unittest.TestCase):
    response_mock = None
    auth0_mock = None
    apis = None
    api_specs = setup_api_specs()

    def setup_method(self, method):
        self.response_mock = setup_response_mock()
        self.auth0_mock = Mock()
        self.auth0_mock.get.return_value = self.response_mock

        self.apis = APIs(self.auth0_mock)
        self.apis.registered_apis = [
            {"name": "EtSpekketNavn", "identifier": "EnSpekketIdentifier"}
        ]

    def test_missing_api(self):
        self.apis.registered_apis = []
        assert not self.apis._APIs__api_correct(self.api_specs[0], True)

    def test_wrong_name(self):
        self.apis.registered_apis[0]["name"] = "FeilNavn"
        assert not self.apis._APIs__api_correct(self.api_specs[0], True)

    def test_wrong_signing_alg(self):
        self.apis.registered_apis[0]["signing_alg"] = "tull"
        assert not self.apis._APIs__api_correct(self.api_specs[0], True)

    def test_wrong_skip_consent_value(self):
        self.apis.registered_apis[0][
            "skip_consent_for_verifiable_first_party_clients"
        ] = False
        assert not self.apis._APIs__api_correct(self.api_specs[0], True)

    def test_wrong_allow_offline_access(self):
        self.apis.registered_apis[0]["allow_offline_access"] = True
        assert not self.apis._APIs__api_correct(self.api_specs[0], True)

    def test_wrong_token_lifetime(self):
        self.apis.registered_apis[0]["token_lifetime"] = 123445
        assert not self.apis._APIs__api_correct(self.api_specs[0], True)

    def test_wrong_token_scopes(self):
        self.apis.registered_apis[0]["scopes"] = ["Tullball"]
        assert not self.apis._APIs__api_correct(self.api_specs[0], True)


class ReadApisFromSpecTest(unittest.TestCase):
    apis = None

    def setup_method(self, method):
        self.apis = APIs(Mock())

    def test_read_apis_from_spec(self):
        self.apis._APIs__read_apis_from_spec(
            os.path.join(
                settings.ndla_deploy_path,
                "scripts/pyshare/auth0/test/auth0-config-testfile.yml",
            )
        )
        specs = self.api_specs
        assert len(specs) == 1
        assert specs[0].name == "EtSpekketNavn"
        assert specs[0].identifier == "EnSpekketIdentifier"
