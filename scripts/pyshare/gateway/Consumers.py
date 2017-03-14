import yaml
from .. import ndla_settings as settings
from .. ndla_utils import milestone_message, warning_message


class ConsumerDetail:
    username = None
    client_id = None
    client_secret = None
    rate_second = None
    rate_minute = None
    rate_hour = None

    def __init__(self, username, client_id, client_secret, rate_second, rate_minute, rate_hour):
        self.username = username
        self.client_id = client_id
        self.client_secret = client_secret
        self.rate_second = rate_second
        self.rate_minute = rate_minute
        self.rate_hour = rate_hour


class Consumers:
    api_gateway = None
    consumer_list = []
    kill_list = None

    def __init__(self, api_gateway):
        self.api_gateway = api_gateway

    def setup_consumers(self):
        self.api_gateway.wait_for_api_gateway_to_become_available()
        self.read_consumers()
        self.kill_list = [x["username"] for x in self.api_gateway.get("/consumers").json()["data"]]

        for consumer in self.consumer_list:
            if consumer.username in self.kill_list:
                self.kill_list.remove(consumer.username)

        for target in self.kill_list:
            warning_message("Removing consumer {}.".format(target))
            self.delete_consumer(target)

        for consumer in self.consumer_list:
            if not self.consumer_correct(consumer):
                milestone_message("Recreating consumer {} due to either missing or incorrect configuration.".format(consumer.username))
                self.delete_consumer(consumer.username)
                self.create_consumer(consumer)

    def read_consumers(self):
        with open(settings.kong_config_file, 'r') as stream:
            yml = yaml.load(stream)
            if yml and yml["consumers"]:
                consumers = dict(yml["consumers"])
                for consumer_name in consumers.keys():
                    item = consumers[consumer_name]
                    client_id = item.get("client_id")
                    client_secret = item.get("client_secret")
                    rate_limit = item.get("rate_limit")
                    second = rate_limit.get("second")
                    minute = rate_limit.get("minute")
                    hour = rate_limit.get("hour")
                    self.consumer_list.append(ConsumerDetail(consumer_name, client_id, client_secret, second, minute, hour))

    def consumer_correct(self, consumer):
        return self.jwt_correct(consumer) and self.rate_limit_correct(consumer)

    def jwt_correct(self, consumer):
        response = self.api_gateway.get("/consumers/{}/jwt/".format(consumer.username))
        if response.status_code != 200:
            return False
        else:
            json = response.json()
            jwt_list = json["data"]
            if len(jwt_list) == 0:
                return False

            client_id_matches = jwt_list[0]["key"] == consumer.client_id
            client_secret_matches = jwt_list[0]["secret"] == consumer.client_secret
            if client_id_matches and client_secret_matches:
                return True
            else:
                return False

    def rate_limit_correct(self, consumer):
        consumer_response = self.api_gateway.get("/consumers/{}".format(consumer.username))
        if consumer_response.status_code != 200:
            return False

        consumer_id = consumer_response.json()["id"]
        rate_limit_response = self.api_gateway.get("/plugins?name=rate-limiting&consumer_id={}".format(consumer_id))
        if rate_limit_response.status_code != 200:
            return False

        plugin_list = rate_limit_response.json()["data"]
        if len(plugin_list) == 0:
            return False

        second_matches = plugin_list[0]["config"]["second"] == consumer.rate_second
        minute_matches = plugin_list[0]["config"]["minute"] == consumer.rate_minute
        hour_matches = plugin_list[0]["config"]["hour"] == consumer.rate_hour
        return second_matches and minute_matches and hour_matches

    def delete_consumer(self, consumer_name):
        self.api_gateway.delete("/consumers/{}".format(consumer_name))

    def create_consumer(self, consumer):
        create_consumer_response = self.api_gateway.post("/consumers", {"username": consumer.username})

        if not create_consumer_response.status_code == 201:
            raise Exception("Error creating consumer {}. Received status {} and response {}".format(
                consumer.username, create_consumer_response.status_code, create_consumer_response.json()))

        consumer_id = create_consumer_response.json()["id"]
        generate_jwt_response = self.api_gateway.post("/consumers/{}/jwt".format(consumer_id), {"algorithm": "HS256", "key": consumer.client_id, "secret": consumer.client_secret})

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
