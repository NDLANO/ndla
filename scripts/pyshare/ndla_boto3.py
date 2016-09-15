import boto3
import os

import ndla_settings as settings

__all__ = ['AWSClient']


class Singleton(type):
    _instances = {}

    def __call__(cls, *args, **kwargs):
        if cls not in cls._instances:
            cls._instances[cls] = super(Singleton, cls).__call__(*args, **kwargs)
        return cls._instances[cls]


class AWSClient(object):
    __metaclass__ = Singleton

    def __init__(self):
        self._delete_values()

    def _delete_values(self):
        self._codedeploy = None
        self._s3 = None
        self._sts = None
        self._ec2 = None
        self._aws_creds = None

    def login(self, env_name=None):
        """Called in order to login to separate AWS accounts.
        Necessary before applying terraform commands as well, and thus separated into an own function rather than including in __init__"""
        self._delete_values()  # If relogin, clients must be invalidated.
        if settings.aws_accounts.get(env_name):
            role_arn = "arn:aws:iam::{}:role/adminAccess".format(settings.aws_accounts.get(env_name))
            client = boto3.client('sts')
            response = client.assume_role(RoleArn=role_arn, RoleSessionName=os.environ.get('AWS_ACCESS_KEY_ID'))
            os.environ['AWS_ACCESS_KEY_ID'] = response.get('Credentials').get('AccessKeyId')
            os.environ['AWS_SESSION_TOKEN'] = response.get('Credentials').get('SessionToken')
            os.environ['AWS_SECRET_ACCESS_KEY'] = response.get('Credentials').get('SecretAccessKey')

        self._aws_creds = dict(aws_access_key_id=os.environ.get('AWS_ACCESS_KEY_ID'),
                               aws_secret_access_key=os.environ.get('AWS_SECRET_ACCESS_KEY'),
                               aws_session_token=os.environ.get('AWS_SESSION_TOKEN'))

    @property
    def ec2(self):
        if self._ec2 is None:
            self._ec2_connect()
        return self._ec2

    @property
    def sts(self):
        if self._sts is None:
            self._sts_connect()
        return self._sts

    @property
    def s3(self):
        if self._s3 is None:
            self._s3_connect()
        return self._s3

    @property
    def codedeploy(self):
        if self._codedeploy is None:
            self._codedeploy_connect()
        return self._codedeploy

    def _ec2_connect(self):
        self._ec2 = boto3.client('ec2', **self._aws_creds)
        return self._ec2

    def _sts_connect(self):
        self._sts = boto3.client('sts', **self._aws_creds)
        return self._sts

    def _s3_connect(self):
        self._s3 = boto3.client('s3', **self._aws_creds)
        return self._s3

    def _codedeploy_connect(self):
        self._codedeploy = boto3.client('codedeploy', **self._aws_creds)
        return self._codedeploy
