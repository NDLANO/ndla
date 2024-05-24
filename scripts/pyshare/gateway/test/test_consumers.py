from mock import Mock
import unittest
from ..Consumers import Consumers, ConsumerDetail


class ConsumerCorrectTest(unittest.TestCase):

    def test_consumer_correct_returns_false_when_404(self):
        response_mock = Mock()
        response_mock.status_code = 404

        api_gateway_mock = Mock()
        api_gateway_mock.get.return_value = response_mock
        consumers = Consumers(api_gateway_mock)

        detail = ConsumerDetail(
            "username", "client_id", "client_secret", None, None, None, None
        )
        assert consumers.consumer_correct(detail) is False

    def test_consumer_correct_returns_false_when_client_id_is_different_from_key(self):
        response_mock = Mock()
        response_mock.status_code = 200

        response_mock.json.return_value = {
            "data": [
                {"secret": "this-is-secret", "key": "public-key", "algorithm": "HS256"}
            ]
        }

        api_gateway_mock = Mock()
        api_gateway_mock.get.return_value = response_mock
        consumers = Consumers(api_gateway_mock)

        detail = ConsumerDetail(
            "username", "does-not-match", "this-is-secret", None, None, None, None
        )

        assert consumers.consumer_correct(detail) is False

    def test_consumer_correct_returns_false_when_client_secret_is_different(self):
        response_mock = Mock()
        response_mock.status_code = 200

        response_mock.json.return_value = {
            "data": [
                {"secret": "this-is-secret", "key": "public-key", "algorithm": "HS256"}
            ]
        }

        api_gateway_mock = Mock()
        api_gateway_mock.get.return_value = response_mock
        consumers = Consumers(api_gateway_mock)

        detail = ConsumerDetail(
            "username", "public-key", "this-is-another-secret", None, None, None, None
        )

        assert consumers.consumer_correct(detail) is False

    def test_consumer_correct_returns_false_when_client_algorithm_is_different(self):
        response_mock = Mock()
        response_mock.status_code = 200

        response_mock.json.return_value = {
            "data": [
                {"secret": "this-is-secret", "key": "public-key", "algorithm": "HS256"}
            ]
        }

        api_gateway_mock = Mock()
        api_gateway_mock.get.return_value = response_mock
        consumers = Consumers(api_gateway_mock)

        detail = ConsumerDetail(
            "username", "public-key", None, "this-is-a-public-key2", None, None, None
        )

        assert consumers.consumer_correct(detail) is False

    def test_consumer_correct_returns_false_when_client_algorithm_is_different2(self):
        response_mock = Mock()
        response_mock.status_code = 200

        response_mock.json.return_value = {
            "data": [
                {
                    "rsa_public_key": "this-is-a-rsa-key",
                    "key": "public-key",
                    "algorithm": "RS256",
                }
            ]
        }

        api_gateway_mock = Mock()
        api_gateway_mock.get.return_value = response_mock
        consumers = Consumers(api_gateway_mock)

        detail = ConsumerDetail(
            "username", "public-key", "this-is-a-secret", None, None, None, None
        )

        assert consumers.consumer_correct(detail) is False

    def test_consumer_correct_returns_false_when_no_rate_limit(self):
        jwt_response = {
            "data": [
                {"secret": "this-is-secret", "key": "public-key", "algorithm": "HS256"}
            ]
        }
        consumer_response = {"id": "6ef6dc35-a787-4c0d-ae95-df3da4d222df"}
        rate_response = {"data": []}

        response_mock = Mock()
        response_mock.status_code = 200
        response_mock.json.side_effect = [
            jwt_response,
            consumer_response,
            rate_response,
        ]

        api_gateway_mock = Mock()
        api_gateway_mock.get.return_value = response_mock
        consumers = Consumers(api_gateway_mock)

        detail = ConsumerDetail(
            "username", "public-key", "this-is-secret", None, 100, 6000, 360000
        )

        assert consumers.consumer_correct(detail) is False

    def test_consumer_correct_returns_false_when_no_rate_limit_second_is_different(
        self,
    ):
        jwt_response = {
            "data": [
                {"secret": "this-is-secret", "key": "public-key", "algorithm": "HS256"}
            ]
        }
        consumer_response = {"id": "6ef6dc35-a787-4c0d-ae95-df3da4d222df"}
        rate_response = {
            "data": [{"config": {"minute": 6000, "hour": 360000, "second": 1}}]
        }

        response_mock = Mock()
        response_mock.status_code = 200
        response_mock.json.side_effect = [
            jwt_response,
            consumer_response,
            rate_response,
        ]

        api_gateway_mock = Mock()
        api_gateway_mock.get.return_value = response_mock
        consumers = Consumers(api_gateway_mock)

        detail = ConsumerDetail(
            "username", "public-key", "this-is-secret", None, 100, 6000, 360000
        )

        assert consumers.consumer_correct(detail) is False

    def test_consumer_correct_returns_false_when_no_rate_limit_minute_is_different(
        self,
    ):
        jwt_response = {
            "data": [
                {"secret": "this-is-secret", "key": "public-key", "algorithm": "HS256"}
            ]
        }
        consumer_response = {"id": "6ef6dc35-a787-4c0d-ae95-df3da4d222df"}
        rate_response = {
            "data": [{"config": {"minute": 6, "hour": 360000, "second": 100}}]
        }

        response_mock = Mock()
        response_mock.status_code = 200
        response_mock.json.side_effect = [
            jwt_response,
            consumer_response,
            rate_response,
        ]

        api_gateway_mock = Mock()
        api_gateway_mock.get.return_value = response_mock
        consumers = Consumers(api_gateway_mock)

        detail = ConsumerDetail(
            "username", "public-key", "this-is-secret", None, 100, 6000, 360000
        )

        assert consumers.consumer_correct(detail) is False

    def test_consumer_correct_returns_false_when_no_rate_limit_hour_is_different(self):
        jwt_response = {
            "data": [
                {"secret": "this-is-secret", "key": "public-key", "algorithm": "HS256"}
            ]
        }
        consumer_response = {"id": "6ef6dc35-a787-4c0d-ae95-df3da4d222df"}
        rate_response = {
            "data": [{"config": {"minute": 6000, "hour": 36, "second": 100}}]
        }

        response_mock = Mock()
        response_mock.status_code = 200
        response_mock.json.side_effect = [
            jwt_response,
            consumer_response,
            rate_response,
        ]

        api_gateway_mock = Mock()
        api_gateway_mock.get.return_value = response_mock
        consumers = Consumers(api_gateway_mock)

        detail = ConsumerDetail(
            "username", "public-key", "this-is-secret", None, 100, 6000, 360000
        )

        assert consumers.consumer_correct(detail) is False

    def test_consumer_correct_returns_true_when_matching_HS256_Algorithm(self):
        jwt_response = {
            "data": [
                {"secret": "this-is-secret", "key": "public-key", "algorithm": "HS256"}
            ]
        }
        consumer_response = {"id": "6ef6dc35-a787-4c0d-ae95-df3da4d222df"}
        rate_response = {
            "data": [{"config": {"minute": 6000, "hour": 360000, "second": 100}}]
        }

        response_mock = Mock()
        response_mock.status_code = 200
        response_mock.json.side_effect = [
            jwt_response,
            consumer_response,
            rate_response,
        ]

        api_gateway_mock = Mock()
        api_gateway_mock.get.return_value = response_mock
        consumers = Consumers(api_gateway_mock)

        detail = ConsumerDetail(
            "username", "public-key", "this-is-secret", None, 100, 6000, 360000
        )

        assert consumers.consumer_correct(detail) is True

    def test_consumer_correct_returns_true_when_matching_RS256_Algorithm(self):
        jwt_response = {
            "data": [
                {
                    "rsa_public_key": "this-is-a-rsa-key",
                    "key": "public-key",
                    "algorithm": "RS256",
                }
            ]
        }
        consumer_response = {"id": "6ef6dc35-a787-4c0d-ae95-df3da4d222df"}
        rate_response = {
            "data": [{"config": {"minute": 6000, "hour": 360000, "second": 100}}]
        }

        response_mock = Mock()
        response_mock.status_code = 200
        response_mock.json.side_effect = [
            jwt_response,
            consumer_response,
            rate_response,
        ]

        api_gateway_mock = Mock()
        api_gateway_mock.get.return_value = response_mock
        consumers = Consumers(api_gateway_mock)

        detail = ConsumerDetail(
            "username", "public-key", None, "this-is-a-rsa-key", 100, 6000, 360000
        )

        assert consumers.consumer_correct(detail) is True
