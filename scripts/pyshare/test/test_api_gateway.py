import requests
import requests_mock
from pyshare.api_gateway import ApiGateway, ComponentRouting

session = requests.Session()
adapter = requests_mock.Adapter()
session.mount('mock', adapter)


class MockTunnel(object):
    local_bind_address = None
    local_bind_port = None

    def __init__(self, addr, port):
        self.local_bind_address = addr
        self.local_bind_port = port

BIND_ADDRESS = "localhost"
BIND_PORT = "123"
tunnel = MockTunnel(BIND_ADDRESS, BIND_PORT)


@requests_mock.mock()
def test_api_gateway_url_2(m):
    m.get("http://{}:{}/status".format(BIND_ADDRESS, BIND_PORT), text='data')


def test_api_gateway_url():
    assert ApiGateway("local", tunnel, None).\
               api_gateway_url("/min-kontekstpath") == "http://localhost:123/min-kontekstpath"


def test_remove_from_kill_list():
    api_gateway = ApiGateway("local", tunnel, None)
    api_gateway.kill_list = ["komponent1", "komponent2"]
    api_gateway.remove_from_kill_list("komponent1")
    assert api_gateway.kill_list == ["komponent2"]


def test_endpoint_returned_is_correct():
    api_gateway = ApiGateway("local", tunnel, None)
    api_gateway.endpoints = {
        "c1": "http://www.c1.no",
        "c2": "http://www.c2.no"}

    api_gateway.components["c1"] = ComponentRouting("c1", "/c1", False, None, None, True, False)
    api_gateway.components["c2"] = ComponentRouting("c2", "/c2", False, None, "http://www.c2-not-used.no", True, False)
    api_gateway.components["c3"] = ComponentRouting("c3", "/c3", False, None, "http://www.c3.no", True, False)
    api_gateway.components["c4"] = ComponentRouting("c4", "/c4", False, None, None, True, False)

    assert api_gateway.endpoint("c1") == "http://www.c1.no"
    assert api_gateway.endpoint("c2") == "http://www.c2.no"
    assert api_gateway.endpoint("c3") == "http://www.c3.no"
    assert api_gateway.endpoint("c4") is None


def test__components_in_environment():
    api_gateway = ApiGateway("prod", tunnel, None)
    api_gateway.endpoints = {}
    api_gateway.components["c1"] = ComponentRouting("c1", "/c1", False, None, "http://www.c1.no", False, False)
    api_gateway.components["c2"] = ComponentRouting("c2", "/c2", False, None, "http://www.c2.no", True, False)

    components_for_env = api_gateway.components_in_environment()
    assert len(components_for_env) == 1
    assert components_for_env[0] == "c2"


@requests_mock.Mocker()
def test_that_component_registered_correctly_returns_false_when_component_not_registered(m):
    component_name = "c1"
    m.get("http://{}:{}/apis/{}".format(BIND_ADDRESS, BIND_PORT, component_name), text='NotFound', status_code=404)
    assert ApiGateway("local", tunnel, None).component_registered_correctly(component_name) is False


@requests_mock.Mocker()
def test_that_component_registered_correctly_returns_false_when_request_path_is_different(m):
    component_name = "c1"
    json_response = '{"request_path": "/noeannet", "upstream_url": "http://www.c1.no", "strip_request_path": false}'
    endpoints = {"c1": "http://www.c1.no"}

    api_gateway = ApiGateway("local", tunnel, endpoints)
    api_gateway.components["c1"] = ComponentRouting("c1", "/c1", False, None, None, True, False)

    m.get("http://{}:{}/apis/{}".format(BIND_ADDRESS, BIND_PORT, component_name), text=json_response)
    assert api_gateway.component_registered_correctly(component_name) is False


@requests_mock.Mocker()
def test_that_component_registered_correctly_returns_false_when_upstream_url_is_different(m):
    component_name = "c1"
    json_response = '{"request_path": "/c1", "upstream_url": "http://www.c1.no", "strip_request_path": false}'
    endpoints = {"c1": "http://www.c1-endret.no"}

    api_gateway = ApiGateway("local", tunnel, endpoints)
    api_gateway.components["c1"] = ComponentRouting("c1", "/c1", None, None, None, True, False)

    m.get("http://{}:{}/apis/{}".format(BIND_ADDRESS, BIND_PORT, component_name), text=json_response)
    assert api_gateway.component_registered_correctly(component_name) is False


@requests_mock.Mocker()
def test_that_component_registered_correctly_returns_false_when_strip_request_path_is_different(m):
    component_name = "c1"
    json_response = '{"request_path": "/c1", "upstream_url": "http://www.c1.no", "strip_request_path": true}'
    endpoints = {"c1": "http://www.c1-endret.no"}

    api_gateway = ApiGateway("local", tunnel, endpoints)
    api_gateway.components["c1"] = ComponentRouting("c1", "/c1", False, None, None, True, False)

    m.get("http://{}:{}/apis/{}".format(BIND_ADDRESS, BIND_PORT, component_name), text=json_response)
    assert api_gateway.component_registered_correctly(component_name) is False


@requests_mock.Mocker()
def test_that_component_registered_correctly_returns_false_when_auth_is_missing(m):
    component_name = "c1"
    comp_response = '{"request_path": "/c1", "upstream_url": "http://www.c1.no", "strip_request_path": false}'
    plugin_response = '{"data":[],"total":0}'
    endpoints = {"c1": "http://www.c1.no"}

    api_gateway = ApiGateway("local", tunnel, endpoints)
    api_gateway.components["c1"] = ComponentRouting("c1", "/c1", False, "app-key", None, True, False)

    m.get("http://{}:{}/apis/{}".format(BIND_ADDRESS, BIND_PORT, component_name), text=comp_response)
    m.get("http://{}:{}/apis/{}/plugins?name=key-auth".format(BIND_ADDRESS, BIND_PORT, component_name), text=plugin_response)
    assert api_gateway.component_registered_correctly(component_name) is False


@requests_mock.Mocker()
def test_that_component_registered_correctly_returns_false_when_auth_is_configured_with_incorrect_key(m):
    component_name = "c1"
    comp_response = '{"request_path": "/c1", "upstream_url": "http://www.c1.no", "strip_request_path": false}'
    plugin_response = '{"data":[{"name":"key-auth","config":{"key_names":["feilnokkel"]}}]}'
    endpoints = {"c1": "http://www.c1.no"}

    api_gateway = ApiGateway("local", tunnel, endpoints)
    api_gateway.components["c1"] = ComponentRouting("c1", "/c1", False, "app-key", None, True, False)

    m.get("http://{}:{}/apis/{}".format(BIND_ADDRESS, BIND_PORT, component_name), text=comp_response)
    m.get("http://{}:{}/apis/{}/plugins?name=key-auth".format(BIND_ADDRESS, BIND_PORT, component_name), text=plugin_response)
    assert api_gateway.component_registered_correctly(component_name) is False


@requests_mock.Mocker()
def test_that_component_registered_correctly_returns_true_when_no_auth(m):
    component_name = "c1"
    json_response = '{"request_path": "/c1", "upstream_url": "http://www.c1.no", "strip_request_path": false}'
    endpoints = {"c1": "http://www.c1.no"}

    api_gateway = ApiGateway("local", tunnel, endpoints)
    api_gateway.components["c1"] = ComponentRouting("c1", "/c1", False, None, None, True, False)

    m.get("http://{}:{}/apis/{}".format(BIND_ADDRESS, BIND_PORT, component_name), text=json_response)
    assert api_gateway.component_registered_correctly(component_name) is True


@requests_mock.Mocker()
def test_that_component_registered_correctly_returns_true_when_all_correct(m):
    component_name = "c1"
    comp_response = '{"request_path": "/c1", "upstream_url": "http://www.c1.no", "strip_request_path": true}'
    plugin_response = '{"data":[{"name":"key-auth","config":{"key_names":["app-key"]}}]}'
    endpoints = {"c1": "http://www.c1.no"}

    api_gateway = ApiGateway("local", tunnel, endpoints)
    api_gateway.components["c1"] = ComponentRouting("c1", "/c1", True, "app-key", None, True, False)

    m.get("http://{}:{}/apis/{}".format(BIND_ADDRESS, BIND_PORT, component_name), text=comp_response)
    m.get("http://{}:{}/apis/{}/plugins?name=key-auth".format(BIND_ADDRESS, BIND_PORT, component_name), text=plugin_response)
    assert api_gateway.component_registered_correctly(component_name) is True


@requests_mock.Mocker()
def test_that_endpoints_from_components_returns_all_components_with_no_upstream_url(m):
    api_gateway = ApiGateway("local", tunnel)
    api_gateway.components["c1"] = ComponentRouting("c1", "/c1", True, "app-key", None, True, False)
    api_gateway.components["c2"] = ComponentRouting("c1", "/c1", True, "app-key", None, True, False)
    api_gateway.components["c3"] = ComponentRouting("c1", "/c1", True, "app-key", "http://upstream.url", True, False)

    endpoints = api_gateway.endpoints_from_components()
    assert len(endpoints) == 2
    assert endpoints["c1"] == "http://c1.ndla-local"
    assert endpoints["c2"] == "http://c2.ndla-local"

