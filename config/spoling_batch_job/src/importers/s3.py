import boto3
from os.path import basename

class S3:
    def __init__(self, bucket_name, spole_job_name):
        self._bucket_name = bucket_name
        self._spole_job_name = spole_job_name
        self.__client = boto3.client("s3")

    def upload_log_for_subject(subject_name, file_path):
        s3_key = self.__s3_key(subject_name, file_path)
        with open(file_path, "rb") as data:
            self.__client.upload_file(file_path, self._bucket_name, s3_key)

    def __s3_key(self, subject_name, file_path):
        filename = basename(file_path)
        return "{job_name}/{subject}/{filename}" \
            .format(job_name=self._spole_job_name, subject=subject_name, filename=filename)

