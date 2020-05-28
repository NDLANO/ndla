import json
import time
import io

from .ndla_boto3 import AWSClient
from botocore.exceptions import ClientError
import random
import string


class S3(object):
    env_name = None
    bucket_name = None

    def __init__(self, bucket_name, env_name=None):
        self.env_name = env_name
        self.bucket_name = bucket_name

    def upload_as_json(self, remote_file_name, json_document, keep_existing_values=True):
        bucket = self.bucket_name

        if keep_existing_values and self.file_exists(remote_file_name):
            existing_json_document = self.download_as_json(remote_file_name)
            json_document = self._merge_with_existing_document(existing_json_document, json_document)

        with AWSClient(self.env_name) as client:
            client.s3.put_object(Body=bytes(json.dumps(json_document), "utf-8"), Bucket=bucket, Key=remote_file_name,
                                 ServerSideEncryption="AES256")

    @staticmethod
    def _merge_with_existing_document(existing_json_document, new_json_document):
        return dict(list(existing_json_document.items()) + list(new_json_document.items()))

    def download_as_json(self, file_name):
        bucket = self.bucket_name
        with AWSClient(self.env_name) as client:
            s3_response_object = client.s3.get_object(Bucket=bucket, Key=file_name)
            try:
                return json.loads(s3_response_object['Body'].read())
            except:
                return {}

    def file_exists(self, key):
        def get_code(response):
            return response.get('ResponseMetadata', {}).get('HTTPStatusCode')

        try:
            resp = self.get_object_meta(key)
            return get_code(resp) == 200
        except ClientError as err:
            code = get_code(err.response)
            if code == 404:
                return False
            raise err

    def get_object_meta(self, key):
        with AWSClient(self.env_name) as client:
            return client.s3.head_object(Bucket=self.bucket_name, Key=key)

    def list_objects(self, prefix=""):
        def s3_objects_sort_by_date(lst, newest_first=True):
            return sorted(lst, key=lambda x: time.mktime(x['LastModified'].timetuple()), reverse=newest_first)

        with AWSClient(self.env_name) as client:
            paginator = client.s3.get_paginator("list_objects_v2")
            objects = []
            for page in paginator.paginate(Bucket=self.bucket_name, Prefix=prefix):
                objects.extend(page.get("Contents", []))

            return s3_objects_sort_by_date(objects)

    def download_file(self, filename, destination):
        with AWSClient(self.env_name) as client:
            client.s3.download_file(self.bucket_name, filename, destination)

    def download_fileobj(self, filename):
        obj = io.BytesIO()
        with AWSClient(self.env_name) as client:
            client.s3.download_fileobj(self.bucket_name, filename, obj)
            return obj


    def upload_fileobj(self, filename, bytes_obj, content_type="binary/octet-stream"):
        bytes_obj.seek(0)  # This is to make sure the entire bytes object is uploaded
        with AWSClient(self.env_name) as client:
            client.s3.upload_fileobj(bytes_obj, self.bucket_name, filename, ExtraArgs={"ContentType": content_type})

    def upload_file(self, src_filepath, dest_key, content_type="binary/octet-stream"):
        with AWSClient(self.env_name) as client:
            client.s3.upload_file(src_filepath, self.bucket_name, dest_key, ExtraArgs={"ContentType": content_type})

    def upload_as_file(self, remote_file_name, document):
        with AWSClient(self.env_name) as client:
            client.s3.put_object(
                Body=bytes(document, "utf-8"),
                Bucket=self.bucket_name,
                Key=remote_file_name,
                ServerSideEncryption="AES256")

    def delete_files(self, prefix):
        with AWSClient(self.env_name) as client:
            objects = client.s3.list_objects(
                Bucket=self.bucket_name,
                Prefix=prefix)
            for object in objects.get("Contents"):
                client.s3.delete_object(
                    Bucket=self.bucket_name,
                    Key=object["Key"])
