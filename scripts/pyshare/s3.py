import json
import StringIO
from ndla_boto3 import AWSClient


class S3(object):
    env_name = None
    bucket_name = None

    def __init__(self, env_name, bucket_name):
        self.env_name = env_name
        self.bucket_name = bucket_name

    def upload_as_json(self, file_name, json_document):
        bucket = "{}.{}".format(self.env_name, self.bucket_name)
        file_content = StringIO.StringIO(json.dumps(json_document))

        print "uploading to S3: bucket = %s, file name: %s" % (bucket, file_name)

        AWSClient().login(self.env_name)
        AWSClient().s3.upload_fileobj(
            file_content,
            bucket,
            file_name,
            ExtraArgs={"ServerSideEncryption": "AES256"})

    def download_as_json(self, file_name):
        bucket = "{}.{}".format(self.env_name, self.bucket_name)
        file_content = StringIO.StringIO()

        AWSClient().login(self.env_name)
        AWSClient().s3.download_fileobj(bucket, file_name, file_content)
        json_doc = json.loads(file_content.getvalue())
        file_content.close()
        return json_doc
