import boto3
import datetime
import json
import os
import shlex
import tempfile
from subprocess import call
from zipfile import ZipFile

from shutil import make_archive, copyfile
from .. import ndla_settings as settings
from ..kubectl import Kubectl
from ..ndla_settings import cloud_spoling_source_code_directory, cloud_spoling_s3_bucket, \
    aws_spole_batch_job_que_name, aws_accounts, batch_path
from ..ndla_utils import generate_batch_zip, milestone_message
from ..s3 import S3
from ..AwsBatch import get_fetchandrun_environment_dictionary, AwsBatch


class CloudSpoling:
    def __init__(self, settings):
        self.env = settings["env"]
        self.files = settings["files"]

        timestamp = datetime.datetime.now().strftime("%d%m%Y-%H%M%S")
        self.job_name = "cloud-import-{env}-{timestamp}".format(env=self.env, timestamp=timestamp)

    @staticmethod
    def _create_new_release_directory():
        release_dir = tempfile.mkdtemp()
        call(shlex.split("cp -r {} {}".format(cloud_spoling_source_code_directory, release_dir)))
        return release_dir

    def __prepare_job_files(self):
        zip_location = "cloudspoling.zip"
        generate_batch_zip(batch_path + "/cloudspoling.txt", zip_location)
        with ZipFile(zip_location, "a") as zipfile:
            for file_ in self.files:
                zipfile.write(file_, "import-schemas/{}".format(os.path.basename(file_)))
            zipfile.write(batch_path + "/cloudspoling.sh", "cloudspoling.sh")

        s3 = S3(cloud_spoling_s3_bucket(self.env), self.env)

        dest_key = os.path.join(self.job_name, "job_definition.zip")
        s3.upload_file(zip_location, dest_key)
        call(shlex.split("rm -rf {}".format(zip_location)))

        return "s3://{bucket}/{key}".format(bucket=cloud_spoling_s3_bucket(self.env), key=dest_key)

    def start(self):
        def k8s_start():
            importers_s3_loc = self.__prepare_job_files()
            print(importers_s3_loc)
            docker_image = f"{aws_accounts['prod']}.dkr.ecr.eu-central-1.amazonaws.com/ndla/fetch_and_run"
            print(self.job_name)
            env_dict = get_fetchandrun_environment_dictionary(self.env,
                                                              importers_s3_loc,
                                                              self.job_name,
                                                              cloud_spoling_s3_bucket(self.env))

            import_job = {
                "apiVersion": "batch/v1",
                "kind": "Job",
                "metadata": {
                    "name": self.job_name
                },
                "spec": {
                    "template": {
                        "spec": {
                            "containers": [
                                {
                                    "name": "fetch-and-run",
                                    "image": docker_image,
                                    "command": shlex.split(
                                        f"/usr/local/bin/fetch_and_run.sh "
                                        f"cloudspoling.sh -D import-schemas/ import_schemas {self.env}"),
                                    "env": env_dict
                                }
                            ],
                            "restartPolicy": "Never",
                        }
                    },
                    "backoffLimit": 0
                }
            }

            if Kubectl(self.env).apply(import_job):
                milestone_message(f"Successfully started job {self.job_name}...")
                print(f"Follow the logs with kubectl:")
                print(f"kubectl logs jobs/{self.job_name} -f")

        def batch_start():
            batch = AwsBatch(self.env)

            importers_s3_loc = self.__prepare_job_files()
            print(importers_s3_loc)
            job_definition = batch.new_fetch_and_run_job_definition("{env}-spoling".format(env=self.env), importers_s3_loc,
                                                                    self.job_name, cloud_spoling_s3_bucket(self.env),
                                                                    f"cloudspoling.sh -D import-schemas/ import_schemas {self.env}")
            if job_definition["ResponseMetadata"]["HTTPStatusCode"] not in list(range(200, 300)):
                print("Hmm.. Something went wrong with creating a new batch job definition:")
                print(json.dumps(job_definition, indent=2))
                return

            job_def_name = "{name}:{revision}".format(name=job_definition["jobDefinitionName"],
                                                      revision=job_definition["revision"])
            queue_name = aws_spole_batch_job_que_name(self.env)
            job_id = batch.start_job(self.job_name, job_def_name, queue_name)
            if job_id["ResponseMetadata"]["HTTPStatusCode"] not in list(range(200, 300)):
                print("Hmm.. Something went wrong with starting the batch job:")
                print(json.dumps(job_id, indent=2))
                return

            print(
                "Successfully started job {}. Follow the logs in cloudwatch or with saw (https://github.com/TylerBrock/saw):".format(
                    job_id["jobName"]))
            print("The log stream should be available in a few minutes")
            print("$ saw watch batch-job-spoling --prefix {}".format(self.job_name[:-1]))

        if settings.env_is_k8s_enabled(self.env):
            return k8s_start()
        else:
            return batch_start()


