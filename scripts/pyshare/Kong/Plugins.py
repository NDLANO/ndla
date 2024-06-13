from typing import Any

import ruamel.yaml as yaml
from ..gateway.model.api_gateway_config_models import KongConfig, KongRouteConfig


class PluginManager:
    def __init__(self, env: str, uuids: dict[str, str], data: KongConfig):
        self.env: str = env
        self.plugins_data: KongConfig = data
        self.uuids: dict[str, str] = uuids

    def generate_plugins(self) -> str:
        all_plugins = []
        if self.env != "local":
            plugin_data = self.plugins_data.routes
            for route_name, route_info in plugin_data.items():
                for key, value in route_info.items():
                    plugin = Plugin(route_name, value, self.uuids)
                    plugin_config = plugin._generate_plugin_config()
                    if plugin_config is not None:
                        all_plugins.append(plugin_config)
        prometheus_plugin = {
            "name": "prometheus",
            "config": {
                "per_consumer": False,
                "status_code_metrics": True,
                "latency_metrics": True,
            },
        }
        all_plugins.append(prometheus_plugin)
        structured_services = {"plugins": all_plugins}
        return str(yaml.dump(structured_services, default_flow_style=False))


class Plugin:
    def __init__(self, name: str, info: KongRouteConfig, uuids: dict[str, str]):
        self.name: str = name
        self.info: KongRouteConfig = info
        self.uuids: dict[str, str] = uuids
        self.response_cache = self.info.response_caching

    def _generate_plugin_config(self) -> dict[Any, Any] | None:
        if self.info.response_caching or self.info.response_caching == "long":
            return self._generate_request_transformer(self.info)
        return None

    def _generate_request_transformer(self, data: KongRouteConfig) -> dict[Any, Any]:
        upstream_url = "upstream-url:" + self._get_upstream_url()
        return {
            "consumer": "anonymous-access",
            "enabled": True,
            "name": "request-transformer",
            "config": {
                "append": {"headers": [upstream_url]},
                "remove": {"headers": ["Authorization", "upstream-url"]},
            },
            "protocols": ["grpc", "grpcs", "http", "https"],
            "route": self.uuids.get(f"{self.name}_{data.type}"),
        }

    def _get_upstream_url(self) -> str:
        if self.name == "github":
            return "https://api.github.com"
        elif self.name == "grep":
            return "https://data.udir.no"
        return f"http://{self.name}.default.svc.cluster.local"

    def _get_route(self, data: KongRouteConfig) -> list[str]:
        if self.name == "github":
            return ["github"]
        elif self.name == "grep":
            return ["grep"]
        return data.paths

    def _response_cache_name(self) -> str | None:
        if self.response_cache and self.response_cache == "long":
            return "response_caching_long"
        elif self.response_cache:
            return "response_caching"
        else:
            return None
