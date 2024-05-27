from mock import Mock
import unittest

from ..Routing import Routing, ComponentRouting


class EndpointsCorrectTest(unittest.TestCase):
    def test_endpoint_returned_is_correct(self):
        endpoints = {"c1": "http://www.c1.no", "c2": "http://www.c2.no"}

        routing = Routing("local", Mock(), endpoints)
        routing.components["c1"] = ComponentRouting(
            "c1", "c1", "/c1", False, None, True, False, True, True
        )
        routing.components["c2"] = ComponentRouting(
            "c2",
            "c2",
            "/c2",
            False,
            "http://www.c2-not-used.no",
            True,
            False,
            True,
            True,
        )
        routing.components["c3"] = ComponentRouting(
            "c3", "c3", "/c3", False, "http://www.c3.no", True, False, True, True
        )
        routing.components["c4"] = ComponentRouting(
            "c4", "c4", "/c4", False, None, True, False, True, True
        )

        assert routing.endpoint("c1") == "http://www.c1.no"
        assert routing.endpoint("c2") == "http://www.c2.no"
        assert routing.endpoint("c3") == "http://www.c3.no"
        assert routing.endpoint("c4") is None

    def test_that_endpoints_from_components_returns_all_components_with_no_upstream_url(
        self,
    ):
        routing = Routing("local", Mock(), {})
        routing.components["c1"] = ComponentRouting(
            "c1", "c1", "/c1", True, None, True, False, True, True
        )
        routing.components["c2"] = ComponentRouting(
            "c2", "c2", "/c1", True, None, True, False, True, True
        )
        routing.components["c3"] = ComponentRouting(
            "c3", "c3", "/c1", True, "http://upstream.url", True, False, True, True
        )

        endpoints = routing.endpoints_from_components()
        assert len(endpoints) == 2
        assert endpoints["c1"] == "http://c1.ndla-local"
        assert endpoints["c2"] == "http://c2.ndla-local"


class ComponentsInEnvironmentTest(unittest.TestCase):
    def test__components_in_environment(self):
        routing = Routing("prod", Mock(), {})
        routing.components["c1"] = ComponentRouting(
            "c1", "c1", "/c1", False, "http://www.c1.no", False, False, True, True
        )
        routing.components["c2"] = ComponentRouting(
            "c2", "c2", "/c2", False, "http://www.c2.no", True, False, True, True
        )

        components_for_env = routing.components_in_environment()
        assert len(components_for_env) == 1
        assert components_for_env[0] == "c2"


class ComponentRegisteredCorrectlyTest(unittest.TestCase):
    api_gateway_mock = None
    response_mock = None

    def setUp(self):
        self.response_mock = Mock()
        self.api_gateway_mock = Mock()
        self.api_gateway_mock.get.return_value = self.response_mock

    def test_that_component_registered_correctly_returns_false_when_component_not_registered(
        self,
    ):
        self.response_mock.status_code = 404
        assert (
            Routing("prod", self.api_gateway_mock).component_registered_correctly("c1")
            is False
        )

    def test_that_component_registered_correctly_returns_false_when_request_path_is_different(
        self,
    ):
        self.response_mock.status_code = 200
        self.response_mock.json.return_value = {
            "uris": ["/noeannet"],
            "upstream_url": "http://www.c1.no",
            "strip_uri": False,
            "hosts": ["*.ndla.no"],
        }
        routing = Routing("prod", self.api_gateway_mock, {"c1": "http://www.c1.no"})
        routing.components["c1"] = ComponentRouting(
            "c1", "c1", ["/c1"], False, None, True, False, True, True
        )
        assert routing.component_registered_correctly("c1") is False

    def test_that_component_registered_correctly_returns_false_when_upstream_url_is_different(
        self,
    ):
        self.response_mock.status_code = 200
        self.response_mock.json.return_value = {
            "uris": ["/c1"],
            "upstream_url": "http://www.c1.no",
            "strip_uri": False,
            "hosts": ["*.ndla.no"],
        }
        routing = Routing(
            "prod", self.api_gateway_mock, {"c1": "http://www.c1-endret.no"}
        )
        routing.components["c1"] = ComponentRouting(
            "c1", "c1", ["/c1"], False, None, True, False, True, True
        )
        assert routing.component_registered_correctly("c1") is False

    def test_that_component_registered_correctly_returns_false_when_strip_request_path_is_different(
        self,
    ):
        self.response_mock.status_code = 200
        self.response_mock.json.return_value = {
            "uris": ["/c1"],
            "upstream_url": "http://www.c1.no",
            "strip_uri": True,
            "hosts": ["*.ndla.no"],
        }
        routing = Routing("prod", self.api_gateway_mock, {"c1": "http://www.c1.no"})
        routing.components["c1"] = ComponentRouting(
            "c1", "c1", ["/c1"], False, None, True, False, True, True
        )
        assert routing.component_registered_correctly("c1") is False

    def test_that_component_registered_correctly_returns_false_when_jwt_is_missing(
        self,
    ):
        comp_response = {
            "uris": ["/c1"],
            "upstream_url": "http://www.c1.no",
            "strip_uri": False,
            "hosts": ["*.ndla.no"],
        }
        plugin_response = {"data": [], "total": 0}
        self.response_mock.status_code = 200
        self.response_mock.json.side_effect = [comp_response, plugin_response]
        routing = Routing("prod", self.api_gateway_mock, {"c1": "http://www.c1.no"})
        routing.components["c1"] = ComponentRouting(
            "c1", "c1", ["/c1"], False, None, True, True, True, True
        )
        assert routing.component_registered_correctly("c1") is False

    def test_that_component_registered_correctly_returns_false_when_jwt_present_but_should_not(
        self,
    ):
        comp_response = {
            "uris": ["/c1"],
            "upstream_url": "http://www.c1.no",
            "strip_uri": False,
            "hosts": ["*.ndla.no"],
        }
        plugin_response = {"data": [{"name": "jwt"}]}
        self.response_mock.status_code = 200
        self.response_mock.json.side_effect = [comp_response, plugin_response]
        routing = Routing("prod", self.api_gateway_mock, {"c1": "http://www.c1.no"})
        routing.components["c1"] = ComponentRouting(
            "c1", "c1", ["/c1"], False, None, True, False, True, True
        )
        assert routing.component_registered_correctly("c1") is False

    def test_that_component_registered_correctly_returns_true_when_no_jwt(self):
        comp_response = {
            "uris": ["/c1"],
            "upstream_url": "http://www.c1.no",
            "strip_uri": False,
            "hosts": ["*.ndla.no"],
        }
        jwt_response = {"data": [], "total": 0}
        cors_response = {"data": [{"name": "cors"}]}
        correlation_response = {"data": [{"name": "correlation-id"}]}

        self.response_mock.status_code = 200
        self.response_mock.json.side_effect = [
            comp_response,
            jwt_response,
            cors_response,
            correlation_response,
        ]
        routing = Routing("prod", self.api_gateway_mock, {"c1": "http://www.c1.no"})
        routing.components["c1"] = ComponentRouting(
            "c1", "c1", ["/c1"], False, None, True, False, True, True
        )
        assert routing.component_registered_correctly("c1") is True

    def test_that_component_registered_correctly_returns_false_when_no_cors(self):
        comp_response = {
            "uris": ["/c1"],
            "upstream_url": "http://www.c1.no",
            "strip_uri": False,
            "hosts": ["*.ndla.no"],
        }
        jwt_response = {"data": [], "total": 0}
        cors_response = {"data": [], "total": 0}

        self.response_mock.status_code = 200
        self.response_mock.json.side_effect = [
            comp_response,
            jwt_response,
            cors_response,
        ]
        routing = Routing("prod", self.api_gateway_mock, {"c1": "http://www.c1.no"})
        routing.components["c1"] = ComponentRouting(
            "c1", "c1", ["/c1"], False, None, True, False, True, True
        )
        assert routing.component_registered_correctly("c1") is False

    def test_that_component_registered_correctly_returns_true_when_no_jwt_and_no_cors_no_correlation(
        self,
    ):
        comp_response = {
            "uris": ["/c1"],
            "upstream_url": "http://www.c1.no",
            "strip_uri": False,
            "hosts": ["*.ndla.no"],
        }
        jwt_response = {"data": [], "total": 0}
        cors_response = {"data": [], "total": 0}
        correlation_response = {"data": [], "total": 0}

        self.response_mock.status_code = 200
        self.response_mock.json.side_effect = [
            comp_response,
            jwt_response,
            cors_response,
            correlation_response,
        ]
        routing = Routing("prod", self.api_gateway_mock, {"c1": "http://www.c1.no"})
        routing.components["c1"] = ComponentRouting(
            "c1", "c1", ["/c1"], False, None, True, False, False, False
        )
        assert routing.component_registered_correctly("c1") is True

    def test_that_component_registered_correctly_returns_true_when_no_correlation_id(
        self,
    ):
        comp_response = {
            "uris": ["/c1"],
            "upstream_url": "http://www.c1.no",
            "strip_uri": False,
            "hosts": ["*.ndla.no"],
        }
        jwt_response = {"data": [{"name": "jwt"}]}
        cors_response = {"data": [{"name": "cors"}]}
        correlation_response = {"data": [], "total": 0}

        self.response_mock.status_code = 200
        self.response_mock.json.side_effect = [
            comp_response,
            jwt_response,
            cors_response,
            correlation_response,
        ]
        routing = Routing("prod", self.api_gateway_mock, {"c1": "http://www.c1.no"})
        routing.components["c1"] = ComponentRouting(
            "c1", "c1", ["/c1"], False, None, True, True, True, False
        )
        assert routing.component_registered_correctly("c1") is True

    def test_that_component_registered_correctly_returns_true_when_all_correct(self):
        comp_response = {
            "uris": ["/c1"],
            "upstream_url": "http://www.c1.no",
            "strip_uri": True,
            "hosts": ["*.ndla.no"],
        }
        jwt_response = {"data": [{"name": "jwt"}]}
        cors_response = {"data": [{"name": "cors"}]}
        correlation_response = {"data": [{"name": "correlation-id"}]}

        self.response_mock.status_code = 200
        self.response_mock.json.side_effect = [
            comp_response,
            jwt_response,
            cors_response,
            correlation_response,
        ]
        routing = Routing("prod", self.api_gateway_mock, {"c1": "http://www.c1.no"})
        routing.components["c1"] = ComponentRouting(
            "c1", "c1", ["/c1"], True, None, True, True, True, True
        )
        assert routing.component_registered_correctly("c1") is True
