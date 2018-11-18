import io
import json
import time

from .ndla_boto3 import AWSClient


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

        AWSClient().login(self.env_name)
        AWSClient().s3.put_object(Body=bytes(json.dumps(json_document), "utf-8"), Bucket=bucket, Key=remote_file_name, ServerSideEncryption="AES256")

    @staticmethod
    def _merge_with_existing_document(existing_json_document, new_json_document):
        return dict(list(existing_json_document.items()) + list(new_json_document.items()))

    def download_as_json(self, file_name):
        bucket = self.bucket_name
        AWSClient().login(self.env_name)

        s3_response_object = AWSClient().s3.get_object(Bucket=bucket, Key=file_name)
        try:
            return json.loads(s3_response_object['Body'].read())
        except:
            return {}

    def file_exists(self, key):
        for object in self.list_objects():
            if object["Key"] == key:
                return True
        return False

    def get_object_meta(self, key):
        AWSClient().login(self.env_name)
        return AWSClient().s3.head_object(Bucket=self.bucket_name, Key=key)

    def list_objects(self, prefix=""):
        def s3_objects_sort_by_date(lst, newest_first=True):
            return sorted(lst.get("Contents", []), key=lambda x: time.mktime(x['LastModified'].timetuple()), reverse=newest_first)

        AWSClient().login(self.env_name)
        return s3_objects_sort_by_date(AWSClient().s3.list_objects_v2(Bucket=self.bucket_name, Prefix=prefix))

    def download_file(self, filename, destination):
        AWSClient().login(self.env_name)
        AWSClient().s3.download_file(self.bucket_name, filename, destination)

    def upload_file(self, src_filepath, dest_key, content_type="binary/octet-stream"):
        AWSClient().login(self.env_name)
        AWSClient().s3.upload_file(src_filepath, self.bucket_name, dest_key, ExtraArgs={"ContentType": content_type})

    def upload_as_file(self, remote_file_name, document):
        file_content = io.StringIO(document)

        AWSClient().login(self.env_name)
        AWSClient().s3.upload_fileobj(
            file_content,
            self.bucket_name,
            remote_file_name,
            ExtraArgs={"ServerSideEncryption": "AES256"})
