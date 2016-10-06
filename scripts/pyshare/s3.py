import json
import StringIO
from ndla_boto3 import AWSClient


class S3(object):
    env_name = None
    bucket_name = None

    def __init__(self, env_name, bucket_name):
        self.env_name = env_name
        self.bucket_name = bucket_name

    def upload_as_json(self, db_details):
        bucket = "{}.{}".format(self.env_name, self.bucket_name)
        file_name = "{}.secrets".format(db_details["user"])
        file_content = StringIO.StringIO(json.dumps(db_details))

        AWSClient().login(self.env_name)
        AWSClient().s3.upload_fileobj(
            file_content,
            bucket,
            file_name,
            ExtraArgs={"ServerSideEncryption": "AES256"})
