import atexit
import os
import threading
from types import TracebackType
from typing import Any, Self, cast

import boto3

from . import ndla_settings as settings
from .exceptions import NdlaError
from .ndla_utils import fail_with_message, warning_message


def strip_none(d: dict[str, str | None]) -> dict[str, str]:
    return {k: v for k, v in d.items() if v is not None}


class AWSClient:
    def __init__(
        self,
        environment: str,
        region: str | None = None,
    ):
        self._original_env_values: dict[str, str | None] = {}
        self._env_overridden = False
        self.env = environment
        self.region = region

        try:
            self._session = boto3.Session(region_name=self.region)
        except Exception as e:  # noqa: BLE001
            fail_with_message(
                f"AWS credentials or config is invalid. Error from Boto3:\n  {e}"
            )

        self._ec2_resource = None

        self._refresh_timer: threading.Timer | None = None
        atexit.register(self.logout)

    def login(self, override_environment: bool = True) -> None:
        """Called in order to login to separate AWS accounts.
        This will not change environment, but only create a session/update credentials.
        """
        credentials = self._session.get_credentials()
        if credentials is None:
            raise NdlaError("AWS credentials was `None`")

        current_account_id = self.sts.get_caller_identity()["Account"]
        is_test_account = current_account_id == settings.aws_accounts["test"]
        account_env = "test" if self.env in settings.local_environments else self.env
        is_correct_account = current_account_id == settings.aws_accounts.get(
            account_env
        )

        if not is_correct_account and is_test_account:
            role_name = self._role_to_use()
            role_arn = f"arn:aws:iam::{settings.aws_accounts.get(account_env)}:role/{role_name}"
            sts_creds = self.sts.assume_role(
                RoleArn=role_arn, RoleSessionName=credentials.access_key
            ).get("Credentials")
            self._session = boto3.Session(
                aws_access_key_id=sts_creds.get("AccessKeyId"),
                aws_secret_access_key=sts_creds.get("SecretAccessKey"),
                aws_session_token=sts_creds.get("SessionToken"),
                region_name=self.region,
            )
        elif not is_correct_account:
            fail_with_message(
                f"Your AWS credentials are neither for {self.env} nor test (for assuming role)"
            )
        elif (
            is_correct_account
            and settings.runtime_env == "local"
            and not is_test_account
        ):
            warning_message(f"Using existing credentials for AWS account in {self.env}")

        if override_environment:
            self._apply_env_vars()

        if hasattr(self, "_refresh_timer") and self._refresh_timer:
            self._refresh_timer.cancel()

        self.schedule_credential_refresh()

    def schedule_credential_refresh(self) -> None:
        refresh_time = 50 * 60
        self._refresh_timer = threading.Timer(refresh_time, self._refresh_credentials)
        self._refresh_timer.start()

    def _refresh_credentials(self) -> None:
        print("Refreshing AWS credentials.")
        self.login()

    def logout(self) -> None:
        if self._refresh_timer:
            self._refresh_timer.cancel()
            self._refresh_timer = None
        self._restore_env_vars()

    def _apply_env_vars(self) -> None:
        env_vars = self.env_vars
        for key, value in env_vars.items():
            if key not in self._original_env_values:
                self._original_env_values[key] = os.environ.get(key)
            os.environ[key] = value
        self._env_overridden = True

    def _restore_env_vars(self) -> None:
        if not self._env_overridden:
            return
        for key, original_value in self._original_env_values.items():
            if original_value is None:
                os.environ.pop(key, None)
            else:
                os.environ[key] = original_value
        self._original_env_values.clear()
        self._env_overridden = False

    @property
    def env_vars(self) -> dict[str, str]:
        creds = self._session.get_credentials()
        return (
            {
                "AWS_ACCESS_KEY_ID": creds.access_key,
                "AWS_SECRET_ACCESS_KEY": creds.secret_key,
                "AWS_SESSION_TOKEN": creds.token or "",
            }
            if creds is not None
            else {}
        )

    def _role_to_use(self) -> str:
        creds = self._session.get_credentials()
        access_key = creds.access_key if creds is not None else None
        if self.env == "prod" and settings.ci_aws_release_client_id == access_key:
            return "releaseAccess"
        else:
            return "adminAccess"

    def __enter__(self) -> Self:
        """Calls login. Not thread safe."""
        self.login()
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc_val: BaseException | None,
        exc_tb: TracebackType | None,
    ) -> None:
        self.logout()

    @staticmethod
    def get_current_user() -> dict[Any, Any]:
        with AWSClient("test") as c:
            return cast(dict[Any, Any], c.iam.get_user())

    @property
    def ec2(self) -> Any:
        return self._session.client("ec2")

    @property
    def sts(self) -> Any:
        return self._session.client("sts")

    @property
    def s3(self) -> Any:
        return self._session.client("s3")

    @property
    def ec2_resource(self) -> Any:
        if self._ec2_resource is None:
            self._ec2_resource = self._session.resource("ec2", region_name=self.region)
        return self._ec2_resource

    @property
    def autoscaling(self) -> Any:
        return self._session.client("autoscaling")

    @property
    def elb(self) -> Any:
        return self._session.client("elb")

    @property
    def ecr(self) -> Any:
        return self._session.client("ecr")

    @property
    def route53(self) -> Any:
        return self._session.client("route53")

    @property
    def cloudfront(self) -> Any:
        return self._session.client("cloudfront", region_name=self.region)

    @property
    def iam(self) -> Any:
        return self._session.client("iam")
