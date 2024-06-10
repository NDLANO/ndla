import threading
from typing import Any, cast

import boto3
import os
import atexit

from typing_extensions import Self

from . import ndla_settings as settings


def strip_none(d: dict[str, str | None]) -> dict[str, str]:
    return {k: v for k, v in d.items() if v is not None}


class AWSClient:
    def __init__(
        self,
        environment: str,
        region: str | None = None,
        aws_credentials: dict[str, str] | None = None,
    ):
        self.env = environment
        self.region = region
        self.aws_credentials = aws_credentials or {}

        self.environment_aws_credentials = {
            "AWS_ACCESS_KEY_ID": os.environ.get("AWS_ACCESS_KEY_ID"),
            "AWS_SESSION_TOKEN": os.environ.get("AWS_SESSION_TOKEN"),
            "AWS_SECRET_ACCESS_KEY": os.environ.get("AWS_SECRET_ACCESS_KEY"),
        }

        self._elb = None
        self._codedeploy = None
        self._s3 = None
        self._sts = None
        self._ec2 = None
        self._ec2_resource = None
        self._autoscaling = None
        self._iam = None
        self._ecr = None
        self._route53 = None

        self._refresh_timer: threading.Timer | None = None
        atexit.register(self.stop_credential_refresh)

    def _login(self, update_environment: bool = False) -> dict[str, str] | None:
        """Called in order to login to separate AWS accounts.
        This will not change environment, but only create a session/update credentials in self.aws_credentials.
        """
        if settings.runtime_env != "local":
            # Run on server, use IAM-role
            session = boto3.session.Session()
            credentials = session.get_credentials()
            if credentials:
                self.aws_credentials = strip_none(
                    {
                        "aws_access_key_id": credentials.access_key,
                        "aws_secret_access_key": credentials.secret_key,
                        "aws_session_token": credentials.token,
                    }
                )

        elif self.env != "test" and settings.aws_accounts.get(self.env):
            role_name = self._role_to_use()
            role_arn = "arn:aws:iam::{}:role/{}".format(
                settings.aws_accounts.get(self.env), role_name
            )
            client = boto3.client("sts")
            response = client.assume_role(
                RoleArn=role_arn, RoleSessionName=os.environ.get("AWS_ACCESS_KEY_ID")
            )
            self.aws_credentials = dict(
                aws_access_key_id=response.get("Credentials").get("AccessKeyId"),
                aws_secret_access_key=response.get("Credentials").get(
                    "SecretAccessKey"
                ),
                aws_session_token=response.get("Credentials").get("SessionToken"),
            )
        else:
            # Use credentials the process was started with to 'log' into envs without account
            self.aws_credentials = strip_none(
                {
                    "aws_access_key_id": settings.ORIGINAL_ENV.get("AWS_ACCESS_KEY_ID"),
                    "aws_secret_access_key": settings.ORIGINAL_ENV.get(
                        "AWS_SECRET_ACCESS_KEY"
                    ),
                    "aws_session_token": settings.ORIGINAL_ENV.get(
                        "AWS_SESSION_TOKEN", ""
                    ),
                }
            )

        if hasattr(self, "_refresh_timer") and self._refresh_timer:
            self._refresh_timer.cancel()

        if update_environment:
            self._set_access_credentials()

        self.schedule_credential_refresh(update_environment)
        return self.aws_credentials

    def schedule_credential_refresh(self, update_environment: bool) -> None:
        refresh_time = 50 * 60
        self._refresh_timer = threading.Timer(
            refresh_time, self._refresh_credentials, args=(update_environment,)
        )
        self._refresh_timer.start()

    def _refresh_credentials(self, update_environment: bool) -> None:
        print("Refreshing AWS credentials.")
        self._login(update_environment)

    def stop_credential_refresh(self) -> None:
        if self._refresh_timer:
            self._refresh_timer.cancel()
            self._refresh_timer = None

    @property
    def env_vars(self) -> dict[str, str]:
        creds = self.aws_credentials
        return {
            "AWS_ACCESS_KEY_ID": creds.get("aws_access_key_id", ""),
            "AWS_SESSION_TOKEN": creds.get("aws_session_token", ""),
            "AWS_SECRET_ACCESS_KEY": creds.get("aws_secret_access_key", ""),
        }

    def _role_to_use(self) -> str:
        is_travis_key = (
            settings.travis_aws_release_client_id
            == self.environment_aws_credentials["AWS_ACCESS_KEY_ID"]
        )
        if self.env == "prod" and is_travis_key:
            return "releaseAccess"
        else:
            return "adminAccess"

    def _set_access_credentials(self) -> None:
        os.environ["AWS_ACCESS_KEY_ID"] = self.aws_credentials.get(
            "aws_access_key_id", ""
        )
        os.environ["AWS_SESSION_TOKEN"] = self.aws_credentials.get(
            "aws_session_token", ""
        )
        os.environ["AWS_SECRET_ACCESS_KEY"] = self.aws_credentials.get(
            "aws_secret_access_key", ""
        )

    def __enter__(self) -> Self:
        """Calls login and actually updates os.environ with credentials. Not thread safe."""
        self._login(update_environment=True)
        return self

    def __exit__(self, exc_type: Any, exc_val: Any, exc_tb: Any) -> None:
        self.stop_credential_refresh()
        for key, value in self.environment_aws_credentials.items():
            if key in os.environ.keys() and not value:
                del os.environ[key]
            elif key in os.environ.keys() and value:
                os.environ[key] = value

    @staticmethod
    def get_current_user() -> dict[Any, Any]:
        with AWSClient("test") as c:
            return cast(dict[Any, Any], c.iam.get_user())

    @property
    def ec2(self) -> Any:
        return self._connect("ec2")

    @property
    def sts(self) -> Any:
        return self._connect("sts")

    @property
    def s3(self) -> Any:
        return self._connect("s3")

    @property
    def ec2_resource(self) -> Any:
        if self._ec2_resource is None:
            self._ec2_resource = self._connect_resource("ec2")
        return self._ec2_resource

    @property
    def autoscaling(self) -> Any:
        return self._connect("autoscaling")

    @property
    def elb(self) -> Any:
        return self._connect("elb")

    @property
    def ecr(self) -> Any:
        return self._connect("ecr")

    @property
    def route53(self) -> Any:
        return self._connect("route53")

    @property
    def iam(self) -> Any:
        return self._connect("iam")

    def _connect(self, service: str) -> Any:
        try:
            client = boto3.client(  # type: ignore
                service, region_name=self.region, **self.aws_credentials
            )
        except TypeError:
            if not self.aws_credentials:
                raise Exception(
                    "You have to login using AWSClient.login before referencing any of the clients."
                )
            else:
                raise
        return client

    def _connect_resource(self, service: str) -> Any:
        try:
            resource = boto3.resource(  # type: ignore
                service, region_name=self.region, **self.aws_credentials
            )
        except TypeError:
            if not self.aws_credentials:
                raise Exception(
                    "You have to login using AWSClient.login before referencing any of the clients or resources."
                )
            else:
                raise
        return resource

    def get_credentials(self) -> dict[str, str]:
        return self.aws_credentials
