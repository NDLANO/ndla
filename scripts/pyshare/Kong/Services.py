from typing import Tuple, Any

import ruamel.yaml as yaml
from .gateway_util import create_upstream_host

from .. import ndla_settings as settings
from .model.api_gateway_config_models import (
    KongConfig,
    KongService,
    KongRoute,
    UpstreamHost,
    KongRouteConfig,
)


class CustomDumper(yaml.Dumper):  # type: ignore
    def ignore_aliases(self, data: Any) -> bool:
        return True


class ServiceManager:
    def __init__(self, env: str, uuids: dict[str, str], data: KongConfig):
        self.env = env
        self.uuids = uuids
        self.services_data = data

    def _flatten_list_of_lists(self, list_of_lists: list[list[Any]]) -> list[Any]:
        return [item for sublist in list_of_lists for item in sublist]

    def generate_services(self) -> str:
        all_services: list[Any] = []
        cache_services: list[Any] = []
        cache_long: list[Any] = []

        service_data = self.services_data.services
        route_data = self.services_data.routes

        response_cache_structure: dict[str, Any] | None = None
        response_cache_long_structure: dict[str, Any] | None = None

        for service_name, service_info in service_data.items():
            service = Service(
                service_name, service_info, route_data, self.env, self.uuids
            )
            if service_name == "response_caching":
                response_cache_structure = service.build_response_cache(8080)
                cache_services.insert(0, response_cache_structure)
            elif service_name == "response_caching_long":
                response_cache_long_structure = service.build_response_cache(8081)
                cache_long.insert(0, response_cache_long_structure)
            else:
                service_config, response_cache, response_long = (
                    service.generate_service_config()
                )
                if service_config:
                    all_services.extend(service_config)
                if response_cache:
                    cache_services.append(response_cache)
                if response_long:
                    cache_long.append(response_long)

        if cache_services and response_cache_structure:
            routes = cache_services[1:]
            response_cache_structure["routes"] = sorted(
                self._flatten_list_of_lists(routes), key=lambda x: x["id"]
            )
        if cache_long and response_cache_long_structure:
            routes = cache_long[1:]
            response_cache_long_structure["routes"] = sorted(
                self._flatten_list_of_lists(routes), key=lambda x: x["id"]
            )

        all_services.append(response_cache_structure)
        all_services.append(response_cache_long_structure)

        all_services.sort(key=lambda x: x["name"])

        structured_services = {"services": all_services}

        dumped: str = str(
            yaml.dump(
                structured_services, default_flow_style=False, Dumper=CustomDumper
            )
        )
        return dumped


class Service:
    def __init__(
        self,
        name: str,
        info: KongService,
        route: dict[str, KongRoute],
        env: str,
        uuids: dict[str, str],
    ):
        self.name: str = name
        self.info: KongService = info
        self.route: KongRoute | None = route.get(name)
        self.env: str = env
        self.uuids: dict[str, str] = uuids

    def build_response_cache(self, port: int) -> dict[Any, Any]:
        return {
            "name": self.name,
            "enabled": True,
            "connect_timeout": 300000,
            "read_timeout": 300000,
            "write_timeout": 300000,
            "retries": 5,
            "protocol": "http",
            "host": "localhost",
            "port": port,
        }

    def _create_upstream_host(self, set_upstream: bool = False) -> str:
        host = create_upstream_host(self.env, self.name, self.info)
        upstream_path = (
            self.route and self.route.open and self.route.open.upstream_path or ""
        )

        if isinstance(self.info.upstream_host, UpstreamHost) or self.name == "groups":
            protocol = "https://"
        else:
            protocol = "http://"

        if set_upstream:
            return protocol + host + upstream_path
        return host

    def _create_service_config(
        self, route: KongRouteConfig, only_route: bool = False, cache: bool = False
    ) -> dict[Any, Any]:
        if only_route:
            return self._setup_routes(self.name, route, cache)
        else:
            upstream_host = self._create_upstream_host()
            service_config = {
                "name": self.name,
                "enabled": True,
                "connect_timeout": 300000,
                "read_timeout": 300000,
                "write_timeout": 300000,
                "retries": 5,
                "protocol": self.info.scheme or "http",
                "host": upstream_host,
                "port": self.info.port or 80,
            }
            if self.info.path:
                service_config["path"] = self.info.path
            if not route.response_caching or self.env == settings.local_environment:
                service_config["routes"] = [self._setup_routes(self.name, route, cache)]
            return service_config

    def _set_request_transformer(self) -> dict[Any, Any]:
        return {
            "config": {
                "append": {
                    "headers": [f"upstream-url: {self._create_upstream_host(True)}"]
                },
                "remove": {"headers": ["upstream-url"]},
            },
            "enabled": True,
            "name": "request-transformer",
            "protocols": ["grpc", "grpcs", "http", "https"],
        }

    def _set_correlation_id(self) -> dict[Any, Any]:
        return {
            "config": {
                "echo_downstream": False,
                "generator": "uuid",
                "header_name": "X-Correlation-ID",
            },
            "enabled": True,
            "name": "correlation-id",
            "protocols": ["grpc", "grpcs", "http", "https"],
        }

    def _set_cors(self) -> dict[Any, Any]:
        return {
            "config": {
                "credentials": True,
                "exposed_headers": ["*"],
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
                "max_age": None,
                "methods": ["GET", "POST", "PUT", "PATCH", "DELETE", "HEAD"],
                "origins": ["*"],
                "preflight_continue": False,
            },
            "enabled": True,
            "name": "cors",
            "protocols": ["grpc", "grpcs", "http", "https"],
        }

    def _set_jwt(self) -> dict[Any, Any]:
        return {
            "config": {
                "anonymous": "anonymous-access",
                "claims_to_verify": ["exp"],
                "cookie_names": [],
                "header_names": ["authorization"],
                "key_claim_name": settings.auth0_jwt_key_claim_name,
                "maximum_expiration": 0,
                "run_on_preflight": True,
                "secret_is_base64": False,
                "uri_param_names": ["jwt"],
            },
            "enabled": True,
            "name": "jwt",
            "protocols": ["grpc", "grpcs", "http", "https"],
        }

    def _set_up_hosts(self) -> list[str]:
        if self.env == "local":
            return settings.local_allowed_hosts
        elif self.env == "test":
            return settings.ndla_allowed_hosts
        return []

    def _setup_routes(
        self, service_name: str, route: KongRouteConfig, cache: bool
    ) -> dict[Any, Any]:
        plugins = [
            self._set_correlation_id(),
            self._set_cors(),
        ]
        if cache:
            plugins.append(self._set_request_transformer())
        if route.type == "secured":
            plugins.append(self._set_jwt())
        route_config = {
            "hosts": self._set_up_hosts(),
            "https_redirect_status_code": 426,
            "id": self.uuids.get(f"{service_name}_{route.type}"),
            "path_handling": "v0",
            "paths": route.paths,
            "plugins": plugins,
            "preserve_host": route.preserve_host,
            "protocols": ["http"],
            "regex_priority": 0,
            "request_buffering": True,
            "response_buffering": True,
            "strip_path": route.strip_path,
        }
        return route_config

    def generate_service_config(self) -> Tuple[list[Any], list[Any], list[Any]]:
        service: list[Any] = []
        response_cache: list[Any] = []
        response_long: list[Any] = []
        if self.route is None:
            raise Exception("Route is not defined for service: " + self.name)

        append_to_service = False

        secured_response_cacing = (
            self.route.secured and self.route.secured.response_caching
        )
        open_response_caching = self.route.open and self.route.open.response_caching
        should_skip = (
            not secured_response_cacing
            and not open_response_caching
            or self.env == settings.local_environment
        )

        if should_skip:
            service = self._configure_non_cached_routes(service)
        else:
            for _, route_value in self.route.items():
                if route_value.response_caching and not route_value.long_caching:
                    response_cache.append(
                        self._create_service_config(
                            route_value, only_route=True, cache=True
                        )
                    )
                    if append_to_service or len(self.route.items()) == 1:
                        service.append(self._create_service_config(route_value))
                    append_to_service = True
                elif route_value.response_caching and route_value.long_caching:
                    if route_value.long_caching:
                        response_long.append(
                            self._create_service_config(
                                route_value, only_route=True, cache=True
                            )
                        )
                        if append_to_service or len(self.route.items()) == 1:
                            service.append(self._create_service_config(route_value))
                        append_to_service = True
                else:
                    service.append(self._create_service_config(route_value))
        return service, response_cache, response_long

    def _configure_non_cached_routes(self, service: list[Any]) -> list[Any]:
        secured_config, open_config = None, None
        if self.route and self.route.secured:
            secured_config = self._create_service_config(self.route.secured)
        if self.route and self.route.open:
            if secured_config is None:
                open_config = self._create_service_config(self.route.open)
            else:
                open_config = self._create_service_config(self.route.open, True)
        if secured_config and open_config and "routes" in secured_config:
            self._merge_route_configs(secured_config, open_config)
        if secured_config:
            service.append(secured_config)
        elif open_config:
            service.append(open_config)
        return service

    def _merge_route_configs(
        self, secured_config: dict[Any, Any], open_config: dict[Any, Any]
    ) -> None:
        secured_config["routes"].append(
            {
                "hosts": open_config.get("hosts", []),
                "https_redirect_status_code": open_config.get(
                    "https_redirect_status_code", 426
                ),
                "id": open_config.get("id", "default-id"),
                "path_handling": open_config.get("path_handling", "v0"),
                "paths": open_config.get("paths", []),
                "plugins": open_config.get("plugins", []),
                "preserve_host": open_config.get("preserve_host", False),
                "protocols": open_config.get("protocols", ["http"]),
                "regex_priority": open_config.get("regex_priority", 0),
                "request_buffering": open_config.get("request_buffering", True),
                "response_buffering": open_config.get("response_buffering", True),
                "strip_path": open_config.get("strip_path", False),
            }
        )
