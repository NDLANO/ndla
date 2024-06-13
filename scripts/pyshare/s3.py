import json
import time
import io
from typing import Any, cast

from typing_extensions import Self

from .ndla_boto3 import AWSClient
from botocore.exceptions import ClientError
import random
import string


def random_string(string_length: int = 8) -> str:
    letters = string.ascii_lowercase
    return "".join(random.choice(letters) for i in range(string_length))


def with_extension(fn: str, ext: str | None) -> str:
    if not ext:
        return fn
    else:
        return f"{fn}.{ext}"


class S3(object):
    bucket_name = None

    def __init__(
        self,
        bucket_name: str,
        env_name: str,
        aws_credentials: dict[str, str] | None = None,
    ):
        self.env_name = env_name
        self.bucket_name = bucket_name
        self._aws_client: AWSClient | None = None

    def upload_as_json(
        self,
        remote_file_name: str,
        json_document: dict[Any, Any],
        keep_existing_values: bool = True,
    ) -> None:
        bucket = self.bucket_name

        if keep_existing_values and self.file_exists(remote_file_name):
            existing_json_document = self.download_as_json(remote_file_name)
            json_document = self._merge_with_existing_document(
                existing_json_document, json_document
            )

        self.aws_client.s3.put_object(
            Body=bytes(json.dumps(json_document), "utf-8"),
            Bucket=bucket,
            Key=remote_file_name,
            ServerSideEncryption="AES256",
        )

    @staticmethod
    def _merge_with_existing_document(
        existing_json_document: dict[Any, Any], new_json_document: dict[Any, Any]
    ) -> dict[Any, Any]:
        return dict(
            list(existing_json_document.items()) + list(new_json_document.items())
        )

    def download_as_json(self, file_name: str) -> dict[Any, Any]:
        bucket = self.bucket_name
        with AWSClient(self.env_name) as client:
            s3_response_object = client.s3.get_object(Bucket=bucket, Key=file_name)
            try:
                return cast(
                    dict[Any, Any], json.loads(s3_response_object["Body"].read())
                )
            except Exception:
                return {}

    def file_exists(self, key: str) -> bool:
        def get_code(response: Any) -> int | None:
            return cast(
                int | None, response.get("ResponseMetadata", {}).get("HTTPStatusCode")
            )

        try:
            resp = self.get_object_meta(key)
            return get_code(resp) == 200
        except ClientError as err:
            code = get_code(err.response)
            if code == 404:
                return False
            raise err

    def get_object_meta(self, key: str) -> dict[Any, Any]:
        return cast(
            dict[Any, Any],
            self.aws_client.s3.head_object(Bucket=self.bucket_name, Key=key),
        )

    def list_objects(self, prefix: str = "") -> list[Any]:
        def s3_objects_sort_by_date(
            lst: list[Any], newest_first: bool = True
        ) -> list[Any]:
            return sorted(
                lst,
                key=lambda x: time.mktime(x["LastModified"].timetuple()),
                reverse=newest_first,
            )

        paginator = self.aws_client.s3.get_paginator("list_objects_v2")
        objects = []
        for page in paginator.paginate(Bucket=self.bucket_name, Prefix=prefix):
            objects.extend(page.get("Contents", []))

        return s3_objects_sort_by_date(objects)

    def download_file(self, filename: str, destination: str) -> None:
        self.aws_client.s3.download_file(self.bucket_name, filename, destination)

    def download_fileobj(self, filename: str) -> io.BytesIO:
        obj = io.BytesIO()
        self.aws_client.s3.download_fileobj(self.bucket_name, filename, obj)
        return obj

    def upload_fileobj(
        self,
        filename: str,
        bytes_obj: io.BytesIO,
        content_type: str = "binary/octet-stream",
    ) -> None:
        bytes_obj.seek(0)  # This is to make sure the entire bytes object is uploaded
        self.aws_client.s3.upload_fileobj(
            bytes_obj,
            self.bucket_name,
            filename,
            ExtraArgs={"ContentType": content_type},
        )

    def upload_file(
        self,
        src_filepath: str,
        dest_key: str,
        content_type: str = "binary/octet-stream",
    ) -> None:
        print(self.aws_client)
        self.aws_client.s3.upload_file(
            src_filepath,
            self.bucket_name,
            dest_key,
            ExtraArgs={"ContentType": content_type},
        )

    def upload_as_file(self, remote_file_name: str, document: str) -> None:
        self.aws_client.s3.put_object(
            Body=bytes(document, "utf-8"),
            Bucket=self.bucket_name,
            Key=remote_file_name,
            ServerSideEncryption="AES256",
        )

    def delete_files(self, prefix: str) -> None:
        objects = self.aws_client.s3.list_objects(
            Bucket=self.bucket_name, Prefix=prefix
        )
        for object in objects.get("Contents", []):
            self.aws_client.s3.delete_object(Bucket=self.bucket_name, Key=object["Key"])

    def get_unused_filename(self, extension: str | None) -> str:
        attempt: str | None = None
        while not attempt or self.file_exists(attempt):
            attempt = with_extension(random_string(15), extension)
        return attempt

    @property
    def aws_client(self) -> AWSClient:
        if not self._aws_client:
            raise Exception("Tried to access aws_client before it was initialized")
        return self._aws_client

    def __enter__(self, aws_credentials: dict[str, str] | None = None) -> Self:
        with AWSClient(self.env_name, aws_credentials=aws_credentials) as client:
            self._aws_client = client
        return self

    def __exit__(self, exc_type: Any, exc_val: Any, exc_tb: Any) -> None:
        if self._aws_client is not None:
            self._aws_client.stop_credential_refresh()
