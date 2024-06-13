from typing import Any, cast

from ruamel import yaml

from .gateway_util import create_upstream_host
from .model.api_gateway_config_models import kong_config_from_config_file
from .. import ndla_settings as settings
from ..gateway.ApiGateway import ApiGateway
from ..ndla_utils import milestone_message, warning_message, print_json


class Service(object):
    def __init__(
        self,
        service_name: str,
        protocol: str,
        host: str,
        port: int,
        path: str | None,
        enabled: bool,
    ):
        self.service_name = service_name
        self.protocol = protocol
        self.host = host
        self.port = port
        self.path = path
        self.enabled = enabled

    def enabled_for_environment(self, env_name: str) -> bool:
        if env_name == settings.production_environment:
            return self.enabled
        return True


class ServiceRouting(object):
    paths = None
    strip_path = False
    key_auth = None
    upstream_url = None
    add_jwt = None
    allow_cors = None
    response_caching = None

    def __init__(
        self,
        service_name: str,
        route_name: str,
        type: str,
        paths: list[str],
        strip_path: bool,
        upstream_url: str,
        add_jwt: bool,
        allow_cors: bool,
        add_correlation_id: bool,
        response_caching: str | bool,
        preserve_host: bool,
    ):
        self.service_name = service_name
        self.route_name = route_name
        self.type = type
        self.paths = paths
        self.strip_path = strip_path
        self.upstream_url = upstream_url
        self.add_jwt = add_jwt
        self.allow_cors = allow_cors
        self.add_correlation_id = add_correlation_id
        self.response_caching = response_caching
        self.preserve_host = preserve_host

    def response_caching_service_name(self) -> str | None:
        if self.response_caching and self.response_caching == "long":
            return "response_caching_long"
        elif self.response_caching:
            return "response_caching"
        return None


class Routing(object):
    endpoints: dict[Any, Any] = {}
    services: dict[str, Service] = {}
    routes: dict[str, ServiceRouting] = {}
    kill_list = None

    def __init__(
        self,
        env_name: str,
        api_gateway: ApiGateway,
        endpoints: dict[Any, Any] | None = None,
    ):
        self.env_name: str = env_name
        self.api_gateway = api_gateway
        self.endpoints = endpoints or {}
        self.services = {}
        self.routes = {}
        self.hosts = settings.ndla_allowed_hosts
        self.anonymous_access_consumer_id = (
            self.__get_consumer_id_for_anononymous_access()
        )

        if not self.anonymous_access_consumer_id:
            raise Exception("Failed to retrieve consumer for anonymous access")

    def print_routing(self, pretty: bool) -> None:
        self.api_gateway.wait_for_api_gateway_to_become_available()
        response = self.api_gateway.get("/services").json()
        print("Services:")
        print_json(response, pretty)
        response = self.api_gateway.get("/routes").json()
        print("Routes:")
        print_json(response, pretty)

    def setup_routing(self) -> None:
        self.api_gateway.wait_for_api_gateway_to_become_available()
        self.read_service_list()
        self.read_route_list()

        self.kill_list = [
            x["name"] for x in self.api_gateway.get("/services").json()["data"]
        ]

        if not self.endpoints:
            self.endpoints = self.endpoints_from_routes()

        if self.env_name == settings.local_environment:
            self.hosts = settings.local_allowed_hosts

        for service_key in self.services_names_in_environment():
            if service_key in self.kill_list:
                self.kill_list.remove(service_key)

        for service_key in self.kill_list:
            warning_message("Removing service {}.".format(service_key))
            self.delete_service(service_key)

        for service_key in self.services_names_in_environment():
            milestone_message("Recreating service {}".format(service_key))
            self.delete_service(service_key)
            self.create_service(service_key)

    def endpoints_from_routes(self) -> dict[str, str]:
        return {
            route.service_name: "http://{}.{}".format(
                route.service_name, settings.kubernetes_domain
            )
            for route in list(self.routes.values())
        }

    def read_service_list(self) -> None:
        config = kong_config_from_config_file()
        for service_name, item in config.services.items():
            prod_enabled = item.prod_enabled
            host = create_upstream_host(self.env_name, service_name, item)
            port = item.port or 80
            scheme = item.scheme or "http"
            path = item.path

            self.services[service_name] = Service(
                service_name, scheme, host, port, path, prod_enabled
            )

    def read_route_list(self) -> None:
        config = kong_config_from_config_file()
        for service_name, service in config.routes.items():
            cors_allowed = True

            for route_name, route in service.items():
                route_type = route.type
                add_jwt = route_type == "secured"
                route_paths = route.paths
                strip_path = route.strip_path

                route_service = self.services.get(service_name)
                if not route_service:
                    raise Exception(
                        "Service {} not found in service list".format(service_name)
                    )

                service_host = route_service.host
                upstream_path = route.upstream_path or ""
                service_schema = route_service.protocol
                upstream_url = "{}://{}{}".format(
                    service_schema, service_host, upstream_path
                )

                add_correlation_id = True
                response_caching = (
                    route.response_caching if self.env_name != "local" else False
                )
                preserve_host = route.preserve_host

                self.routes[route_paths[0]] = ServiceRouting(
                    service_name,
                    route_paths[0],
                    route_type,
                    route_paths,
                    strip_path,
                    upstream_url,
                    add_jwt,
                    cors_allowed,
                    add_correlation_id,
                    response_caching,
                    preserve_host,
                )

    def __get_consumer_id_for_anononymous_access(self) -> str | None:
        resp = self.api_gateway.get("/consumers")
        if resp.status_code not in range(200, 300):
            raise Exception("Failed to retrieve consumer list")

        anon_cfg = self.__read_anonymous_access_config() or {}
        anonymous_access_consumer_name = anon_cfg.get("consumer_name")
        consumers = resp.json()["data"]
        for consumer in consumers:
            if consumer["username"] == anonymous_access_consumer_name:
                return cast(str, consumer["id"])
        return None

    def __read_anonymous_access_config(self) -> dict[Any, Any] | None:
        with open(settings.kong_config_file, "r") as stream:
            yml = yaml.safe_load(stream)
            if yml:
                return cast(dict[Any, Any], yml.get("anonymous_access", {}))
        return None

    def create_service(self, service_name: str) -> None:
        service_details = self.services[service_name]
        service_timeout = 300 * 1000
        create_service = self.api_gateway.post(
            "/services",
            {
                "name": service_name,
                "protocol": service_details.protocol,
                "host": service_details.host,
                "port": service_details.port,
                "path": service_details.path,
                "connect_timeout": service_timeout,
                "write_timeout": service_timeout,
                "read_timeout": service_timeout,
            },
        )

        if not create_service.status_code == 201:
            raise Exception(
                "Error creating service {}. Received status {} and response {}".format(
                    service_name, create_service.status_code, create_service.json()
                )
            )
        main_service_id = create_service.json()["id"]

        routes = list(
            {
                k: v
                for k, v in iter(self.routes.items())
                if v.service_name == service_name
            }.values()
        )

        for routing_details in routes:
            if routing_details.response_caching:
                rc_name = routing_details.response_caching_service_name()
                service_id = (self.get_registered_service(rc_name or "") or {})["id"]
            else:
                service_id = main_service_id

            create_route = self.api_gateway.post(
                "/routes",
                {
                    "service": {"id": service_id},
                    "protocols": ["http"],
                    "paths": routing_details.paths,
                    "strip_path": routing_details.strip_path,
                    "hosts": self.hosts,
                    "preserve_host": routing_details.preserve_host,
                },
            )

            if not create_route.status_code == 201:
                raise Exception(
                    "Error creating route {}. Received status {} and response {}".format(
                        service_name, create_route.status_code, create_route.json()
                    )
                )

            route_id = create_route.json()["id"]

            if routing_details.add_jwt:
                auth_response = self.api_gateway.post(
                    "/routes/{}/plugins/".format(route_id),
                    {
                        "name": "jwt",
                        "config": {
                            "claims_to_verify": ["exp"],
                            "key_claim_name": settings.auth0_jwt_key_claim_name,
                            "anonymous": self.anonymous_access_consumer_id,
                        },
                    },
                )
                if not auth_response.status_code == 201:
                    raise Exception(
                        "Error adding JWT to {}. Received status {} and response {}".format(
                            service_name,
                            auth_response.status_code,
                            auth_response.json(),
                        )
                    )

            if routing_details.allow_cors:
                cors_response = self.api_gateway.post(
                    "/routes/{}/plugins/".format(route_id),
                    {
                        "name": "cors",
                        "config": {
                            "origins": ["*"],
                            "credentials": True,
                            "headers": [
                                "DNT",
                                "X-CustomHeader",
                                "Keep-Alive",
                                "User-Agent",
                                "X-Requested-With",
                                "If-Modified-Since",
                                "Cache-Control",
                                "Content-Type",
                                "Authorization",
                                "FeideAuthorization",
                                "VersionHash",
                            ],
                            "methods": [
                                "GET",
                                "POST",
                                "PUT",
                                "PATCH",
                                "DELETE",
                                "HEAD",
                            ],
                            "exposed_headers": ["*"],
                        },
                    },
                )
                if not cors_response.status_code == 201:
                    raise Exception(
                        "Error adding CORS to {}. Received status {} and response {}".format(
                            service_name,
                            cors_response.status_code,
                            cors_response.json(),
                        )
                    )

            if routing_details.add_correlation_id:
                correlation_response = self.api_gateway.post(
                    "/routes/{}/plugins/".format(route_id),
                    {
                        "name": "correlation-id",
                        "config": {
                            "header_name": "X-Correlation-ID",
                            "generator": "uuid",
                        },
                    },
                )

                if not correlation_response.status_code == 201:
                    raise Exception(
                        "Error adding Correlation-ID to {}. Received status {} and response {}".format(
                            service_name,
                            correlation_response.status_code,
                            correlation_response.json(),
                        )
                    )

            if routing_details.response_caching:
                endpoint = self.endpoint(routing_details.route_name)
                if not endpoint:
                    raise Exception(
                        'Could not find endpoint for "{}"'.format(service_name)
                    )
                request_transformer_response = self.api_gateway.post(
                    "/routes/{}/plugins/".format(route_id),
                    {
                        "name": "request-transformer",
                        "config": {
                            "remove": {"headers": ["upstream-url"]},
                            "append": {
                                "headers": [
                                    "upstream-url:{endpoint}".format(endpoint=endpoint)
                                ]
                            },
                        },
                    },
                )
                if not request_transformer_response.status_code == 201:
                    raise Exception(
                        "Error adding request transformer plugin to {}. Received status {} and response {}".format(
                            service_name,
                            request_transformer_response.status_code,
                            request_transformer_response.json(),
                        )
                    )

                self.__configure_anonymous_route_consumer(endpoint, route_id)

    def __configure_anonymous_route_consumer(
        self, endpoint: str, route_id: str
    ) -> None:
        request_transformer_response = self.api_gateway.post(
            "/plugins/",
            {
                "name": "request-transformer",
                "route": {"id": route_id},
                "consumer": {"id": self.anonymous_access_consumer_id},
                "config": {
                    "remove": {"headers": ["Authorization", "upstream-url"]},
                    "append": {
                        "headers": ["upstream-url:{endpoint}".format(endpoint=endpoint)]
                    },
                },
            },
        )
        if not request_transformer_response.status_code == 201:
            raise Exception(
                "Error adding anonymous request tranformer plugin to route {}. Received status {} and response {}".format(
                    route_id,
                    request_transformer_response.status_code,
                    request_transformer_response.json(),
                )
            )

    def endpoint(self, route_name: str) -> str | None:
        if route_name in self.routes:
            route_data = self.routes[route_name]
            if route_data.upstream_url:
                return route_data.upstream_url
            return self.endpoints.get(route_data.service_name)
        else:
            return None

    def delete_service(self, component_key: str) -> None:
        routes_response = self.api_gateway.get(
            "/services/{}/routes".format(component_key)
        )
        if routes_response.status_code != 200:
            warning_message(
                "Getting routes for {} failed with status {} and response '{}'".format(
                    component_key, routes_response.status_code, routes_response.text
                )
            )
            return

        routes = routes_response.json()["data"]
        for route in routes:
            route_id = route["id"]
            self.api_gateway.delete("/routes/{}".format(route_id))
        self.api_gateway.delete("/services/{}".format(component_key))

    def get_registered_service(self, service_name: str) -> dict[Any, Any] | None:
        resp = self.api_gateway.get("/services", {"size": 1000})
        if resp.status_code != 200:
            return None
        services = resp.json()["data"]
        for service in services:
            if service["name"] == service_name:
                return cast(dict[Any, Any], service)
        return None

    def services_names_in_environment(self) -> list[str]:
        service_names = list(
            {
                k: v
                for k, v in iter(self.services.items())
                if v.enabled_for_environment(self.env_name)
            }.keys()
        )

        prerequisites = [
            "response_caching",
            "response_caching_long",
        ]  # Some services like response_caching must be created before others
        for pre in prerequisites:
            service_names.remove(pre)

        return prerequisites + service_names
