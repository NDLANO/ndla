import requests
import sys
import time
from .. ndla_utils import warning_message


class ApiGateway(object):
    env_name = None
    tunnel = None

    def __init__(self, env_name, tunnel):
        self.env_name = env_name
        self.tunnel = tunnel

    def get(self, path):
        return requests.get(self.api_gateway_url(path))

    def delete(self, path):
        return requests.delete(self.api_gateway_url(path))

    def post(self, path, data):
        return requests.post(self.api_gateway_url(path), json=data)

    def wait_for_api_gateway_to_become_available(self):
        sleep_between_tries = 2
        number_of_tries = 150
        attempt = 1

        def wait_and_show_progress():
            sys.stdout.write(".")
            sys.stdout.flush()
            time.sleep(sleep_between_tries)
            return 1

        sys.stdout.write("Waiting (max {} seconds) for api-gateway to become available ".format(sleep_between_tries * number_of_tries))
        sys.stdout.flush()
        while attempt <= number_of_tries:
            try:
                if requests.get(self.api_gateway_url("/status")).status_code == 200:
                    print ""
                    return
                else:
                    attempt += wait_and_show_progress()
            except requests.exceptions.ConnectionError:
                attempt += wait_and_show_progress()

        warning_message("Not able to contact api-gateway after {} seconds. Aborting".format(sleep_between_tries * number_of_tries))

    def api_gateway_url(self, context_path):
        return "http://{}:{}{}".format(self.tunnel.local_bind_address, self.tunnel.local_bind_port, context_path)
