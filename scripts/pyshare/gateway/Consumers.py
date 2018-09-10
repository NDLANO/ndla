import yaml

from .. import ndla_settings as settings
from ..ndla_utils import milestone_message, warning_message, print_json


class ConsumerDetail:
    username = None
    client_id = None
    client_secret = None
    rate_second = None
    rate_minute = None
    rate_hour = None
    client_public_key = None

    def __init__(self, username, client_id, client_secret, client_public_key, rate_second, rate_minute, rate_hour):
        self.username = username
        self.client_id = client_id
        self.client_secret = client_secret
        self.rate_second = rate_second
        self.rate_minute = rate_minute
        self.rate_hour = rate_hour
        self.client_public_key = client_public_key


class Consumers:
    api_gateway = None
    consumer_list = []
    kill_list = None
    force_recreate = None
    verbose = None

    def __init__(self, api_gateway, force_recreate, verbose):
        self.api_gateway = api_gateway
        self.force_recreate = force_recreate
        self.verbose = verbose


    def print_consumers(self, verbose):
        self.api_gateway.wait_for_api_gateway_to_become_available()
        response = self.api_gateway.get("/consumers").json()
        print "Consumers:"
        print_json(response, verbose)

        response = self.api_gateway.get("/plugins").json()
        print "Plugins:"
        print_json(response, verbose)


    def setup_consumers(self):
        self.api_gateway.wait_for_api_gateway_to_become_available()
        self.__read_consumers()
        self.kill_list = [x["username"] for x in self.api_gateway.get("/consumers").json()["data"]]

        for consumer in self.consumer_list:
            if consumer.username in self.kill_list:
                self.kill_list.remove(consumer.username)

        for target in self.kill_list:
            warning_message("Removing consumer {}.".format(target))
            self.__delete_consumer(target)

        for consumer in self.consumer_list:
            if not self.consumer_correct(consumer) or self.force_recreate:
                milestone_message("Recreating consumer {} due to either missing or incorrect configuration.".format(consumer.username))
                self.__delete_consumer(consumer.username)
                self.__create_consumer(consumer)

    def __read_consumers(self):
        with open(settings.kong_config_file, 'r') as stream:
            yml = yaml.load(stream)
            if yml and yml["consumers"]:
                consumers = dict(yml["consumers"])
                for consumer_name in consumers.keys():
                    item = consumers[consumer_name]
                    client_id = item.get("client_id")
                    client_secret = item.get("client_secret")
                    client_public_key = item.get("client_public_key")
                    rate_limit = item.get("rate_limit")
                    second = rate_limit.get("second")
                    minute = rate_limit.get("minute")
                    hour = rate_limit.get("hour")
                    if client_secret and client_public_key:
                        raise Exception("Error in configuration for client {}. Both client_secret and client_public_key are defined. Can't decide which to use.".format(client_id))
                    self.consumer_list.append(ConsumerDetail(consumer_name, client_id, client_secret, client_public_key, second, minute, hour))

    def consumer_correct(self, consumer):
        return self.__jwt_correct(consumer) and self.__rate_limit_correct(consumer)

    def __jwt_correct(self, consumer):
        response = self.api_gateway.get("/consumers/{}/jwt/".format(consumer.username))
        if response.status_code != 200:
            if self.verbose:
                print("Got wrong status when querying jwt for consumer with name {}. Expected value: 200. Got value: {}", consumer.username, response.status_code)
            return False
        else:
            json = response.json()
            jwt_list = json["data"]
            if len(jwt_list) == 0:
                return False

            client_id_matches = jwt_list[0]["key"] == consumer.client_id
            client_secret_matches = (jwt_list[0]["algorithm"] == "HS256" and jwt_list[0]["secret"] == consumer.client_secret)
            client_pub_key_matches = (jwt_list[0]["algorithm"] == "RS256" and jwt_list[0]["rsa_public_key"] == consumer.client_public_key)
            if not client_id_matches:
                if self.verbose:
                    self.__print_discrepancy("Client_id", consumer.client_id, jwt_list[0]["key"])
                return False
            if client_secret_matches or client_pub_key_matches:
                return True
            else:
                if self.verbose:
                    if jwt_list[0]["algorithm"] == "RS256":
                        self.__print_discrepancy("RS256 public key", consumer.client_public_key, jwt_list[0]["rsa_public_key"])
                    else:
                        self.__print_discrepancy("HS256 secret", consumer.client_secret, jwt_list[0]["secret"])
                return False

    def __print_discrepancy(self, value, specified, registered):
        print("{} misconfigured.\nRegistered value: \n{}\nSpecified value: \n{}".format(value, registered, specified))

    def __rate_limit_correct(self, consumer):
        consumer_response = self.api_gateway.get("/consumers/{}".format(consumer.username))
        if consumer_response.status_code != 200:
            if self.verbose:
                print("Got wrong status for consumer with name {}. Expected value: 200. Got value: {}", consumer.username, consumer_response.status_code)
            return False

        consumer_id = consumer_response.json()["id"]
        rate_limit_response = self.api_gateway.get("/plugins?name=rate-limiting&consumer_id={}".format(consumer_id))
        if rate_limit_response.status_code != 200:
            if self.verbose:
                print("Got wrong status when querying rate_limit for consumer with name {}. Expected value: 200. Got value: {}", consumer.username, rate_limit_response.status_code)
            return False

        plugin_list = rate_limit_response.json()["data"]
        if len(plugin_list) == 0:
            if self.verbose:
                print("Missing configuration of rate_limit pluging for consumer with name {}. Expected value: 1. Got value: 0", consumer.username)
            return False

        second_matches = plugin_list[0]["config"]["second"] == consumer.rate_second
        minute_matches = plugin_list[0]["config"]["minute"] == consumer.rate_minute
        hour_matches = plugin_list[0]["config"]["hour"] == consumer.rate_hour
        if self.verbose and not hour_matches:
            self.__print_discrepancy("Rate_limit hour for consumer with name: {}".format(consumer.username), consumer.rate_hour, plugin_list[0]["config"]["hour"])
        if self.verbose and not minute_matches:
            self.__print_discrepancy("Rate_limit minute for consumer with name: {}".format(consumer.username), consumer.rate_minute, plugin_list[0]["config"]["minute"])
        if self.verbose and not second_matches:
            self.__print_discrepancy("Rate_limit second for consumer with name: {}".format(consumer.username), consumer.rate_second, plugin_list[0]["config"]["second"])
        return second_matches and minute_matches and hour_matches

    def __delete_consumer(self, consumer_name):
        self.api_gateway.delete("/consumers/{}".format(consumer_name))

    def __create_consumer(self, consumer):
        create_consumer_response = self.api_gateway.post("/consumers", {"username": consumer.username})

        if not create_consumer_response.status_code == 201:
            raise Exception("Error creating consumer {}. Received status {} and response {}".format(
                consumer.username, create_consumer_response.status_code, create_consumer_response.json()))

        # Add JWT-config
        consumer_id = create_consumer_response.json()["id"]
        if consumer.client_secret:
            generate_jwt_response = self.api_gateway.post("/consumers/{}/jwt".format(consumer_id),
                                                          {"algorithm": "HS256", "key": consumer.client_id, "secret": consumer.client_secret})
        else:
            generate_jwt_response = self.api_gateway.post("/consumers/{}/jwt".format(consumer_id),
                                                          {"algorithm": "RS256", "key": consumer.client_id, "rsa_public_key": consumer.client_public_key})

        if not generate_jwt_response.status_code == 201:
            raise Exception("Error creating jwt credentials for user {}. Received status {} and response {}".format(
                consumer.username, generate_jwt_response.status_code, generate_jwt_response.text))

        # Adding rate_limiting for consumer
        rate_limit_response = self.api_gateway.post("/plugins", {
            "name": "rate-limiting",
            "config.policy": "local",
            "consumer_id": consumer_id,
            "config.second": consumer.rate_second,
            "config.minute": consumer.rate_minute,
            "config.hour": consumer.rate_hour})

        if not rate_limit_response.status_code == 201:
            raise Exception("Error defining rate-limiting for user {}. Received status {} and response {}".format(
                consumer.username, rate_limit_response.status_code, rate_limit_response.text))
