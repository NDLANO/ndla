from .MigrateCommand import MigrateCommand
from .. import ndla_settings as settings
from ..ndla_boto3 import AWSClient
from ..ndla_utils import fail_with_message, info_message, milestone_message, confirm
import subprocess
import tempfile
import os
import json
import time

_s3_temp_file = os.path.join(tempfile.gettempdir(), "ndla-tmp-s3buckets.json")


class MigrateS3Command(MigrateCommand):
    @staticmethod
    def help():
        return "Moves content of from one s3 bucket to another"

    def start(self):
        bs = self.get_all_buckets()

        if self.args.from_bucket not in bs or self.args.to_bucket not in bs:
            fail_with_message(
                "One (or more) of the buckets you specified was not in accounts specified in ndla_settings.py")
        from_bucket = f"s3://{self.args.from_bucket}/{self.args.folder or ''}"
        to_bucket = f"s3://{self.args.to_bucket}/{self.args.folder or ''}"

        command = f"aws s3 sync {from_bucket} {to_bucket} {'--acl public-read' if self.args.public else ''}"
        print(command)
        if not self.args.yes:
            if not confirm("Executing '$ {}' do you want to proceed?".format(command), default=True):
                return
        proc = subprocess.Popen(command, shell=True, env=os.environ)
        proc.wait()


    @staticmethod
    def add_args(parser):
        parser.description = MigrateS3Command.help()
        parser.add_argument("from_bucket", help="Bucket to migrate from.")
        parser.add_argument("to_bucket", help="Bucket to migrate to.")

        parser.add_argument("--folder", "-f", help="Folder to copy. May be omitted.", nargs="?")
        parser.add_argument("--public",
                            "-p",
                            action="store_true",
                            help="Make files in bucket publicly available.")
        parser.add_argument("--yes",
                            "-y",
                            action="store_true",
                            help="Skip interactive checks to make sure you know what you are doing.")

    @staticmethod
    def get_all_buckets():
        def __get_buckets_from_temp_cache():
            try:
                with open(_s3_temp_file, 'r') as tf:
                    cached = json.load(tf)
                    if time.time() - cached.get('updated', 0) > 300:
                        return None
                    return cached
            except FileNotFoundError:
                return None

        s3_buckets = __get_buckets_from_temp_cache()

        if s3_buckets:
            return s3_buckets['buckets']
        else:
            buckets = []
            for account_env in settings.aws_accounts:
                with AWSClient(account_env) as client:
                    buckets_in_env = client.s3.list_buckets()['Buckets']
                    bucket_names = [bucket['Name'] for bucket in buckets_in_env]
                    buckets.extend(bucket_names)

            with open(_s3_temp_file, 'w') as tmpfile:
                json.dump({'updated': int(time.time()), 'buckets': buckets}, tmpfile)
            return buckets

    @staticmethod
    def completion():
        return (
            MigrateS3Command.get_all_buckets(),
            MigrateS3Command.get_all_buckets()
        )
