import io
import os

from ruamel.yaml import YAML
from ruamel.yaml.scalarstring import PreservedScalarString as PSS

from .. import ndla_settings as settings
from ..Terraform import TerraformOutput
from ..gateway.model.api_gateway_config_models import (
    KongConfig,
    ConsumerClientConfig,
    RateLimitConfig,
)
from typing import Any, TypedDict, cast


JwtSecretsDict = TypedDict(
    "JwtSecretsDict",
    {
        "key": str,
        "algorithm": str,
        "rsa_public_key": PSS,
        "secret": str,
    },
)

RateLimitingDict = TypedDict(
    "RateLimitingDict",
    {
        "name": str,
        "config": dict[str, Any],
        "enabled": bool,
        "protocols": list[str],
    },
)

ConsumerConfigDict = TypedDict(
    "ConsumerConfigDict",
    {
        "username": str,
        "jwt_secrets": list[JwtSecretsDict],
        "plugins": list[RateLimitingDict],
    },
)


class Consumers:
    def __init__(self, env: str, data: KongConfig):
        self.yaml = YAML()
        self.env: str = env
        self.data: KongConfig = data
        self.redis_host = self.__get_redis_host() if self.env != "local" else None
        self.secrets = self._read_secret("environment_secrets.yml")

    def _get_path(self) -> str:
        return os.path.join(settings.ndla_deploy_path, "scripts", "pyshare", "Kong")

    def _read_secret(self, filepath: str) -> dict[str, str]:
        prints_dir = self._get_path()
        file_path = os.path.join(prints_dir, filepath)
        env = "test" if self.env == "local" else self.env
        with open(file_path, "r") as file:
            data = cast(dict[str, dict[str, str]], self.yaml.load(file))
        return data[env]

    def _get_consumers(self) -> dict[str, ConsumerClientConfig]:
        env_key = "test" if self.env == "local" else self.env
        env_consumers = self.data.consumers.getenv(env_key)
        if not env_consumers:
            return {}
        return env_consumers.clients

    def _get_rate_limits(self) -> dict[str, RateLimitConfig]:
        return self.data.consumers.rate_limit

    def _setup_jwt_secrets(self, name: str) -> JwtSecretsDict:
        env_key = "test" if self.env == "local" else self.env
        public_key = self.data.consumers.get_public_key_for_env(env_key)
        consumer_env = self.data.consumers.getenv(env_key)
        client = consumer_env and consumer_env.clients.get(name)

        if client:
            key = client.client_id
        else:
            key = name

        return {
            "key": key,
            "algorithm": "RS256",
            "rsa_public_key": PSS(public_key),
            "secret": self.secrets[name],
        }

    def _generate_consumer(
        self, consumer_name: str, rate_limits: RateLimitConfig
    ) -> ConsumerConfigDict:
        consumer_config: ConsumerConfigDict = {
            "username": consumer_name,
            "jwt_secrets": [self._setup_jwt_secrets(consumer_name)],
            "plugins": [self._setup_rate_limiting(rate_limits, consumer_name)],
        }
        return consumer_config

    def _setup_rate_limiting(
        self, rate_limits: RateLimitConfig, consumer_name: str
    ) -> RateLimitingDict:
        return {
            "name": "rate-limiting",
            "config": self._rate_limiting_config(rate_limits, consumer_name),
            "enabled": True,
            "protocols": ["grpc", "grpcs", "http", "https"],
        }

    def _rate_limiting_config(
        self, rate_limits: RateLimitConfig, consumer_name: str
    ) -> dict[str, Any]:
        base_config = {
            "day": None,
            "month": None,
            "path": None,
            "year": None,
            "second": rate_limits.second,
            "minute": rate_limits.minute,
            "hour": rate_limits.hour,
            "limit_by": "ip" if consumer_name == "anonymous_access" else "consumer",
            "fault_tolerant": True,
            "hide_client_headers": False,
            "header_name": None,
            "redis_database": 0,
            "redis_port": 6379,
            "redis_ssl": False,
            "redis_ssl_verify": False,
            "redis_timeout": 2000,
            "redis_password": None,
            "redis_username": None,
            "redis_host": None,
            "redis_server_name": None,
        }
        if self.env == "local":
            base_config.update(
                {
                    "policy": "local",
                }
            )
        else:
            base_config.update(
                {
                    "policy": "redis",
                    "redis_host": self.redis_host,
                }
            )
        return base_config

    def __get_redis_host(self) -> str:
        return cast(str, TerraformOutput(self.env).get("api_gateway_redis_host"))

    def _generate_anonymous(self) -> dict[str, Any]:
        rate_limit = self.data.anonymous_access.rate_limit
        username = self.data.anonymous_access.consumer_name
        anonymous_config = {
            "username": username,
            "plugins": [
                self._setup_rate_limiting(rate_limit, "anonymous_access"),
                self._generate_request_transformer(),
            ],
        }
        return anonymous_config

    def _generate_request_transformer(self) -> dict[str, Any]:
        request_transformer_plugin = {
            "name": "request-transformer",
            "enabled": True,
            "config": {
                "http_method": None,
                "remove": {
                    "headers": ["Authorization"],
                },
            },
            "protocols": ["grpc", "grpcs", "http", "https"],
        }
        return request_transformer_plugin

    def generate_consumers(self) -> str:
        def literal_presenter(dumper: Any, data: Any) -> Any:
            return dumper.represent_scalar(
                "tag:yaml.org,2002:str", str(data), style="|"
            )

        self.yaml.representer.add_representer(PSS, literal_presenter)

        all_consumers: list[Any] = []
        consumers = self._get_consumers()
        rate_limits = self._get_rate_limits()
        anonymous_config = self._generate_anonymous()
        all_consumers.append(anonymous_config)

        for consumer_name, consumer_info in consumers.items():
            rate_limit_level = consumer_info.rate_limit
            actual_rate_limits: RateLimitConfig = rate_limits[rate_limit_level]
            consumer_config = self._generate_consumer(consumer_name, actual_rate_limits)
            all_consumers.append(consumer_config)
        structured_consumers = {"consumers": all_consumers}

        stream = io.StringIO()
        self.yaml.dump(structured_consumers, stream)
        yaml_output = stream.getvalue()
        stream.close()
        return yaml_output
