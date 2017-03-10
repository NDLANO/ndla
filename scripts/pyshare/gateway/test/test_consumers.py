from mock import Mock
import unittest
from .. Consumers import Consumers, ConsumerDetail


class ConsumerCorrectTest(unittest.TestCase):

    def test_consumer_correct_returns_false_when_404(self):
        response_mock = Mock()
        response_mock.status_code = 404

        api_gateway_mock = Mock()
        api_gateway_mock.get.return_value = response_mock
        consumers = Consumers(api_gateway_mock)

        detail = ConsumerDetail("username", "client_id", "client_secrete")
        assert consumers.consumer_correct(detail) is False

    def test_consumer_correct_returns_false_when_client_id_is_different_from_key(self):
        response_mock = Mock()
        response_mock.status_code =200

        response_mock.json.return_value = {"data": [{"secret": "this-is-secret", "key": "public-key"}]}

        api_gateway_mock = Mock()
        api_gateway_mock.get.return_value = response_mock
        consumers = Consumers(api_gateway_mock)

        detail = ConsumerDetail("username", "does-not-match", "this-is-secret")

        assert consumers.consumer_correct(detail) is False

    def test_consumer_correct_returns_false_when_client_secret_is_different(self):
        response_mock = Mock()
        response_mock.status_code =200

        response_mock.json.return_value = {"data": [{"secret": "this-is-secret", "key": "public-key"}]}

        api_gateway_mock = Mock()
        api_gateway_mock.get.return_value = response_mock
        consumers = Consumers(api_gateway_mock)

        detail = ConsumerDetail("username", "public-key", "this-is-another-secret")

        assert consumers.consumer_correct(detail) is False

    def test_consumer_correct_returns_true_when_matching(self):
        response_mock = Mock()
        response_mock.status_code =200

        response_mock.json.return_value = {"data": [{"secret": "this-is-secret", "key": "public-key"}]}

        api_gateway_mock = Mock()
        api_gateway_mock.get.return_value = response_mock
        consumers = Consumers(api_gateway_mock)

        detail = ConsumerDetail("username", "public-key", "this-is-secret")

        assert consumers.consumer_correct(detail) is True
