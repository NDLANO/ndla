import json
from ruamel import yaml
from .. import ndla_settings as settings
from ..ndla_utils import milestone_message, warning_message, print_json
from ..Terraform import TerraformOutput


class ConsumerDetail:
    username = None
    client_id = None
    client_secret = None
    rate_second = None
    rate_minute = None
    rate_hour = None
    client_public_key = None

    def __init__(
        self,
        username,
        client_id,
        client_secret,
        client_public_key,
        rate_second,
        rate_minute,
        rate_hour,
    ):
        self.username = username
        self.client_id = client_id
        self.client_secret = client_secret
        self.rate_second = rate_second
        self.rate_minute = rate_minute
        self.rate_hour = rate_hour
        self.client_public_key = client_public_key

    def __repr__(self):
        return "ConsumerDetail({username}, {client_id}, {client_secret}, {client_pub_key}, {rate_sec}, {rate_min}, {rate_hour})".format(
            username=self.username,
            client_id=self.client_id,
            client_secret=self.client_secret,
            client_pub_key=self.client_public_key[:10] + "...",
            rate_sec=self.rate_second,
            rate_min=self.rate_minute,
            rate_hour=self.rate_hour,
        )


class Consumers:
    api_gateway = None
    kill_list = None

    def __init__(self, env, api_gateway):
        self.env = env
        self.api_gateway = api_gateway
        self.redis_host = self.__get_redis_host() if env != "local" else None

    def print_consumers(self, pretty):
        self.api_gateway.wait_for_api_gateway_to_become_available()
        response = self.api_gateway.get("/consumers").json()
        print("Consumers:")
        print_json(response, pretty)

        response = self.api_gateway.get("/plugins").json()
        print("Plugins:")
        print_json(response, pretty)

    def setup_consumers(self):
        self.api_gateway.wait_for_api_gateway_to_become_available()
        consumer_list = self.read_consumers(self.env)
        self.kill_list = [
            x["username"] for x in self.api_gateway.get("/consumers").json()["data"]
        ]

        for consumer in consumer_list:
            if consumer.username in self.kill_list:
                self.kill_list.remove(consumer.username)

        for target in self.kill_list:
            warning_message("Removing consumer {}.".format(target))
            self.delete_consumer(target)

        for consumer in consumer_list:
            milestone_message("Recreating consumer {}".format(consumer.username))
            self.delete_consumer(consumer.username)
            self.create_consumer(consumer, self.env)

    def setup_anonymous_access(self):
        anon_consumer_id = self.__setup_anonymous_consumer()
        self.__setup_anonymous_rate_limiting(anon_consumer_id, self.env)
        self.__setup_anonymous_request_transformer(anon_consumer_id)

    def __get_redis_host(self):
        return TerraformOutput(self.env).get("api_gateway_redis_host")

    def __setup_anonymous_request_transformer(self, anon_consumer_id):
        rate_limit_response = self.api_gateway.post(
            "/plugins",
            {
                "name": "request-transformer",
                "consumer": {"id": anon_consumer_id},
                "config": {"remove": {"headers": ["Authorization"]}},
            },
        )
        if not rate_limit_response.status_code == 201:
            raise Exception(
                "Error defining anonymous request transformer. Received status {} and response {}".format(
                    rate_limit_response.status_code, rate_limit_response.text
                )
            )
        milestone_message("Successfully configured anonymous http request transformer")

    def __setup_anonymous_rate_limiting(self, anon_consumer_id, env):
        rate_limits = self.__read_anonymous_access_config().get("rate_limit")
        data = (
            {
                "name": "rate-limiting",
                "consumer": {"id": anon_consumer_id},
                "config": {
                    "policy": "local",
                    "limit_by": "ip",
                    "second": rate_limits["second"],
                    "minute": rate_limits["minute"],
                    "hour": rate_limits["hour"],
                },
            }
            if env == "local"
            else {
                "name": "rate-limiting",
                "consumer": {"id": anon_consumer_id},
                "config": {
                    "policy": "redis",
                    "redis_host": self.redis_host,
                    "limit_by": "ip",
                    "second": rate_limits["second"],
                    "minute": rate_limits["minute"],
                    "hour": rate_limits["hour"],
                },
            }
        )

        rate_limit_response = self.api_gateway.post("/plugins", data)
        if not rate_limit_response.status_code == 201:
            raise Exception(
                "Error defining anonymous rate-limiting. Received status {} and response {}".format(
                    rate_limit_response.status_code, rate_limit_response.text
                )
            )

        milestone_message(
            "Successfully configured anonymous access rate limiting plugin"
        )

    def __read_anonymous_access_config(self):
        with open(settings.kong_config_file, "r") as stream:
            yml = yaml.safe_load(stream)
            if yml:
                return yml.get("anonymous_access", {})
        return None

    def __get_anonymous_access_consumer(self, username):
        resp = self.api_gateway.get("/consumers")
        if resp.status_code not in range(200, 300):
            raise Exception("Failed to retrieve consumers list")
        for consumer in resp.json()["data"]:
            if consumer["username"] == username:
                return consumer["id"]

    def __setup_anonymous_consumer(self):
        consumer_name = self.__read_anonymous_access_config().get("consumer_name")
        existing_consumer_id = self.__get_anonymous_access_consumer(consumer_name)
        if existing_consumer_id:
            self.api_gateway.delete("/consumers/{id}".format(id=existing_consumer_id))

        create_consumer_response = self.api_gateway.post(
            "/consumers", {"username": consumer_name}
        )

        if not create_consumer_response.status_code == 201:
            raise Exception(
                "Error creating consumer {}. Received status {} and response {}".format(
                    consumer_name,
                    create_consumer_response.status_code,
                    create_consumer_response.json(),
                )
            )

        milestone_message("Successfully configured default anonymous access consumer")
        return create_consumer_response.json()["id"]

    def read_consumers(self, env):
        consumer_list = []
        with open(settings.kong_config_file, "r") as stream:
            yml = yaml.safe_load(stream)
            if yml and yml["consumers"]:
                consumer_config = yml["consumers"]
                rate_limits = consumer_config["rate_limit"]

                consumers_for_env = consumer_config[env]
                env_to_copy = consumers_for_env.get("copy_env")
                if env_to_copy:
                    consumers_for_env = consumer_config[env_to_copy]
                client_public_key = consumers_for_env["public_key"]
                clients = consumers_for_env["clients"]

                for consumer_name in list(clients.keys()):
                    item = clients[consumer_name]
                    client_id = item.get("client_id")
                    client_secret = item.get("client_secret")
                    rate_limit = rate_limits[item["rate_limit"]]
                    second = rate_limit.get("second")
                    minute = rate_limit.get("minute")
                    hour = rate_limit.get("hour")
                    if client_secret and client_public_key:
                        raise Exception(
                            "Error in configuration for client {}. Both client_secret and client_public_key are defined. Can't decide which to use.".format(
                                client_id
                            )
                        )
                    consumer_list.append(
                        ConsumerDetail(
                            consumer_name,
                            client_id,
                            client_secret,
                            client_public_key,
                            second,
                            minute,
                            hour,
                        )
                    )
        return consumer_list

    def delete_consumer(self, consumer_name):
        self.api_gateway.delete("/consumers/{}".format(consumer_name))

    def create_consumer(self, consumer, env):
        create_consumer_response = self.api_gateway.post(
            "/consumers", {"username": consumer.username}
        )

        if not create_consumer_response.status_code == 201:
            raise Exception(
                "Error creating consumer {}. Received status {} and response {}".format(
                    consumer.username,
                    create_consumer_response.status_code,
                    create_consumer_response.json(),
                )
            )

        consumer_id = create_consumer_response.json()["id"]
        if consumer.client_secret:
            data = {
                "algorithm": "HS256",
                "key": consumer.client_id,
                "secret": consumer.client_secret,
            }
            generate_jwt_response = self.api_gateway.post(
                "/consumers/{}/jwt".format(consumer_id), data
            )
        else:
            data = {
                "algorithm": "RS256",
                "key": consumer.client_id,
                "rsa_public_key": consumer.client_public_key,
            }
            generate_jwt_response = self.api_gateway.post(
                "/consumers/{}/jwt".format(consumer_id), data
            )

        if not generate_jwt_response.status_code == 201:
            raise Exception(
                "Error creating jwt credentials for user {}. Received status {} and response {}".format(
                    consumer.username,
                    generate_jwt_response.status_code,
                    generate_jwt_response.text,
                )
            )

        # Adding rate_limiting for consumer
        if env == "local":
            rate_limit_response = self.api_gateway.post(
                "/plugins",
                {
                    "name": "rate-limiting",
                    "config": {
                        "policy": "local",
                        "second": consumer.rate_second,
                        "minute": consumer.rate_minute,
                        "hour": consumer.rate_hour,
                    },
                    "consumer": {"id": consumer_id},
                },
            )
        else:
            rate_limit_response = self.api_gateway.post(
                "/plugins",
                {
                    "name": "rate-limiting",
                    "config": {
                        "policy": "redis",
                        "redis_host": self.redis_host,
                        "second": consumer.rate_second,
                        "minute": consumer.rate_minute,
                        "hour": consumer.rate_hour,
                    },
                    "consumer": {"id": consumer_id},
                },
            )

        if not rate_limit_response.status_code == 201:
            raise Exception(
                "Error defining rate-limiting for user {}. Received status {} and response {}".format(
                    consumer.username,
                    rate_limit_response.status_code,
                    rate_limit_response.text,
                )
            )
