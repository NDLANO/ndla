import json
import StringIO
from ndla_boto3 import AWSClient


class S3(object):
    env_name = None
    bucket_name = None

    def __init__(self, env_name, bucket_name):
        self.env_name = env_name
        self.bucket_name = bucket_name

    def upload_as_json(self, remote_file_name, json_document, truncate_existing=False):
        bucket = "{}.{}".format(self.env_name, self.bucket_name)

        print "uploading to S3: bucket = %s, file name: %s:" % (bucket, remote_file_name)

        if not truncate_existing:
            json_document = self._merge_with_existing_document(remote_file_name, json_document)
        file_content = StringIO.StringIO(json.dumps(json_document))

        print json.dumps(json_document, indent=4)

        AWSClient().login(self.env_name)
        AWSClient().s3.upload_fileobj(
            file_content,
            bucket,
            remote_file_name,
            ExtraArgs={"ServerSideEncryption": "AES256"})

    def _merge_with_existing_document(self, remote_file_name, new_json_document):
        try:
            existing_secrets = self.download_as_json(remote_file_name)
        except:
            existing_secrets = {}
        return dict(existing_secrets.items() + new_json_document.items())

    def download_as_json(self, file_name):
        bucket = "{}.{}".format(self.env_name, self.bucket_name)
        file_content = StringIO.StringIO()

        AWSClient().login(self.env_name)
        AWSClient().s3.download_fileobj(bucket, file_name, file_content)
        json_doc = json.loads(file_content.getvalue())
        file_content.close()
        return json_doc
