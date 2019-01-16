import boto3
import os

from . import ndla_settings as settings

__all__ = ['AWSClient']


class Singleton(type):
    _instances = {}

    def __call__(cls, *args, **kwargs):
        if cls not in cls._instances:
            cls._instances[cls] = super(Singleton, cls).__call__(*args, **kwargs)
        return cls._instances[cls]


class AWSClient(object, metaclass=Singleton):
    def __init__(self):
        self._aws_origcreds = None
        self._delete_values()

    def _delete_values(self):
        self._route53 = None
        self._elb = None
        self._codedeploy = None
        self._s3 = None
        self._sts = None
        self._ec2 = None
        self.aws_creds = None
        self._ec2_resource = None
        self._autoscaling = None
        self._iam = None
        self._ecr = None

        self.current_env = None

    def login(self, env_name=None):
        """Called in order to login to separate AWS accounts.
        Necessary before applying terraform commands as well, and thus separated into an own function rather than including in __init__"""
        if settings.runtime_env != "local":
            # Run on server, use IAM-role
            self._delete_values()  # If relogin, clients must be invalidated.
            session = boto3.session.Session()
            self.aws_creds = dict(aws_access_key_id=session.get_credentials().access_key,
                                  aws_secret_access_key=session.get_credentials().secret_key,
                                  aws_session_token=session.get_credentials().token)
        else:
            self._delete_values()  # If relogin, clients must be invalidated.
            if not self._aws_origcreds:
                self._aws_origcreds = dict(aws_access_key_id=os.environ.get('AWS_ACCESS_KEY_ID'),
                                           aws_secret_access_key=os.environ.get('AWS_SECRET_ACCESS_KEY'),
                                           aws_session_token=os.environ.get('AWS_SESSION_TOKEN'))
            if env_name != "test" and settings.aws_accounts.get(env_name):
                role_arn = "arn:aws:iam::{}:role/adminAccess".format(settings.aws_accounts.get(env_name))
                client = boto3.client('sts')
                response = client.assume_role(RoleArn=role_arn, RoleSessionName=os.environ.get('AWS_ACCESS_KEY_ID'))
                os.environ['AWS_ACCESS_KEY_ID'] = response.get('Credentials').get('AccessKeyId')
                os.environ['AWS_SESSION_TOKEN'] = response.get('Credentials').get('SessionToken')
                os.environ['AWS_SECRET_ACCESS_KEY'] = response.get('Credentials').get('SecretAccessKey')
            else:
                os.environ['AWS_ACCESS_KEY_ID'] = self._aws_origcreds['aws_access_key_id']
                os.environ['AWS_SESSION_TOKEN'] = self._aws_origcreds['aws_session_token'] or ""
                os.environ['AWS_SECRET_ACCESS_KEY'] = self._aws_origcreds['aws_secret_access_key']

            self.aws_creds = dict(aws_access_key_id=os.environ.get('AWS_ACCESS_KEY_ID'),
                                  aws_secret_access_key=os.environ.get('AWS_SECRET_ACCESS_KEY'),
                                  aws_session_token=os.environ.get('AWS_SESSION_TOKEN'))

        self.current_env = env_name

    def get_current_user(self):
        old_env = self.current_env
        self.login()
        user_info = self.iam.get_user()
        self.login(old_env)
        return user_info

    @property
    def ec2(self):
        if self._ec2 is None:
            self._ec2 = self._connect('ec2')
        return self._ec2

    @property
    def sts(self):
        if self._sts is None:
            self._sts = self._connect('sts')
        return self._sts

    @property
    def s3(self):
        if self._s3 is None:
            self._s3 = self._connect('s3')
        return self._s3

    @property
    def codedeploy(self):
        if self._codedeploy is None:
            self._codedeploy = self._connect('codedeploy')
        return self._codedeploy

    def ec2_resource(self, region=None):
        if self._ec2_resource is None:
            self._ec2_resource = self._connect_resource('ec2', region)
        return self._ec2_resource

    @property
    def autoscaling(self):
        if self._autoscaling is None:
            self._autoscaling = self._connect('autoscaling')
        return self._autoscaling

    @property
    def elb(self):
        if self._elb is None:
            self._elb = self._connect('elb')
        return self._elb

    def ecr(self, region=None):
        if self._ecr is None:
            self._ecr = self._connect('ecr', region_name=region)
        return self._ecr

    @property
    def route53(self):
        if self._route53 is None:
            self._route53 = self._connect('route53')
        return self._route53

    @property
    def iam(self):
        if self._iam is None:
            self._iam = self._connect('iam')
        return self._iam

    def _connect(self, service, region_name=None):
        try:
            client = boto3.client(service, **{**self.aws_creds, "region_name": region_name})
        except TypeError:
            if self.aws_creds is None:
                raise Exception("You have to login using AWSClient.login before referencing any of the clients.")
            else:
                raise
        return client

    def _connect_resource(self, service, region_name=None):
        try:
            resource = boto3.resource(service, **{**self.aws_creds, "region_name": region_name})
        except TypeError:
            if self.aws_creds is None:
                raise Exception(
                    "You have to login using AWSClient.login before referencing any of the clients or resources.")
            else:
                raise
        return resource
