import boto3
from os.path import basename

class S3:
    def __init__(self, bucket_name, spole_job_name):
        self._spole_job_name = spole_job_name
        self.__client = boto3.client("s3").Bucket(bucket_name)

    def upload_log_for_subject(self, subject_name, file_path):
        s3_key = self.__s3_key(file_path, subject_name)
        metadata = {
            "Content-Type": "text/plain; charset=utf-8"
        }
        self.__client.put_object(Body=open(file_path), Key=s3_key, Metadata=metadata)


    def upload_log(self, file_path):
        s3_key = self.__s3_key(file_path)
        metadata = {
            "Content-Type": "text/plain; charset=utf-8"
        }
        self.__client.put_object(body=open(file_path), Key=s3_key, Metadata=metadata)

    def __s3_key(self, file_path, subject_name=None):
        filename = basename(file_path)
        if not subject_name:
            return "{job_name}/{filename}".format(job_name=self._spole_job_name, filename=filename)

        return "{job_name}/{subject}/{filename}" \
                .format(job_name=self._spole_job_name, subject=subject_name, filename=filename)

