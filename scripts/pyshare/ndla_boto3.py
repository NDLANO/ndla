import datetime
import boto3
import os

from . import ndla_settings as settings


class AWSClient:
    def __init__(self, environment, region=None, aws_credentials=None):
        self.env = environment
        self.region = region
        self.aws_credentials = aws_credentials

        self.environment_aws_credentials = {
            "AWS_ACCESS_KEY_ID": os.environ.get("AWS_ACCESS_KEY_ID"),
            "AWS_SESSION_TOKEN": os.environ.get("AWS_SESSION_TOKEN"),
            "AWS_SECRET_ACCESS_KEY": os.environ.get("AWS_SECRET_ACCESS_KEY")
        }

        self._elb = None
        self._codedeploy = None
        self._s3 = None
        self._sts = None
        self._ec2 = None
        self._ec2_resource = None
        self._autoscaling = None
        self._iam = None
        self._ecr = None
        self._route53 = None

        self.credential_obtained_at = None

    def login(self):
        """Called in order to login to separate AWS accounts.
        This will not change environment, but only create a session/update credentials in self.aws_credentials.
        """

        if self.aws_credentials and not self._are_credentials_near_expiry():
            return self.aws_credentials

        if settings.runtime_env != "local":
            # Run on server, use IAM-role
            session = boto3.session.Session()
            self.aws_credentials = dict(
                aws_access_key_id=session.get_credentials().access_key,
                aws_secret_access_key=session.get_credentials().secret_key,
                aws_session_token=session.get_credentials().token
            )

        elif self.env != "test" and settings.aws_accounts.get(self.env):
            role_name = self._role_to_use()
            role_arn = "arn:aws:iam::{}:role/{}".format(settings.aws_accounts.get(self.env), role_name)
            client = boto3.client('sts')
            response = client.assume_role(RoleArn=role_arn, RoleSessionName=os.environ.get('AWS_ACCESS_KEY_ID'))
            self.aws_credentials = dict(
                aws_access_key_id=response.get('Credentials').get('AccessKeyId'),
                aws_secret_access_key=response.get('Credentials').get('SecretAccessKey'),
                aws_session_token=response.get('Credentials').get('SessionToken')
            )
        else:
            # Use credentials the process was started with to 'log' into envs without account
            self.aws_credentials = dict(
                aws_access_key_id=settings.ORIGINAL_ENV.get('AWS_ACCESS_KEY_ID'),
                aws_secret_access_key=settings.ORIGINAL_ENV.get('AWS_SECRET_ACCESS_KEY'),
                aws_session_token=settings.ORIGINAL_ENV.get('AWS_SESSION_TOKEN', '')
            )
        
        self.credential_obtained_at = datetime.datetime.now()

        return self.aws_credentials

    def _are_credentials_near_expiry(self):
        if not self.credential_obtained_at:
            return False
        elapsed_time = datetime.datetime.now() - self.credential_obtained_at
        return elapsed_time > datetime.timedelta(minutes=50)
    
    def ensure_credentials(self):
        if self._are_credentials_near_expiry():
            self.login()

    @property
    def env_vars(self):
        return {
            "AWS_ACCESS_KEY_ID": self.aws_credentials.get('aws_access_key_id'),
            "AWS_SESSION_TOKEN": self.aws_credentials.get('aws_session_token'),
            "AWS_SECRET_ACCESS_KEY": self.aws_credentials.get('aws_secret_access_key')
        }

    def _role_to_use(self):
        is_travis_key = settings.travis_aws_release_client_id == self.environment_aws_credentials["AWS_ACCESS_KEY_ID"]
        if self.env == "prod" and is_travis_key:
            return "releaseAccess"
        else:
            return "adminAccess"

    def __enter__(self):
        """Calls login and actually updates os.environ with credentials. Not thread safe."""
        self.login()

        os.environ['AWS_ACCESS_KEY_ID'] = self.aws_credentials.get('aws_access_key_id')
        os.environ['AWS_SESSION_TOKEN'] = self.aws_credentials.get('aws_session_token')
        os.environ['AWS_SECRET_ACCESS_KEY'] = self.aws_credentials.get('aws_secret_access_key')

        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        for key, value in self.environment_aws_credentials.items():
            if key in os.environ.keys() and not value:
                del os.environ[key]
            elif key in os.environ.keys() and value:
                os.environ[key] = value

    @staticmethod
    def get_current_user():
        with AWSClient("test") as c:
            return c.iam.get_user()

    def _get_or_connect_aws(self, service_name, attr_name):
        if self._are_credentials_near_expiry() or getattr(self, attr_name) == None:
            setattr(self, attr_name, self._connect(service_name))
        return getattr(self, attr_name)

    @property
    def ec2(self):
        return self._get_or_connect_aws('ec2', '_ec2')

    @property
    def sts(self):
        return self._get_or_connect_aws('sts', '_sts')

    @property
    def s3(self):
        return self._get_or_connect_aws('s3', '_s3')

    @property
    def codedeploy(self):
        return self._get_or_connect_aws('codedeploy', '_codedeploy')

    @property
    def ec2_resource(self):
        if self._ec2_resource is None:
            self._ec2_resource = self._connect_resource('ec2')
        return self._ec2_resource

    @property
    def autoscaling(self):
        return self._get_or_connect_aws('autoscaling', '_autoscaling')

    @property
    def elb(self):
        return self._get_or_connect_aws('elb', '_elb')

    @property
    def ecr(self):
        return self._get_or_connect_aws('ecr', '_ecr')

    @property
    def route53(self):
        return self._get_or_connect_aws('route53', '_route53')

    @property
    def iam(self):
        return self._get_or_connect_aws('iam', '_iam')

    def _connect(self, service):
        if self.env != "test" and settings.aws_accounts.get(self.env):
            self.ensure_credentials()
        try:
            client = boto3.client(service, region_name=self.region, **self.aws_credentials)
        except TypeError:
            if not self.aws_credentials:
                raise Exception("You have to login using AWSClient.login before referencing any of the clients.")
            else:
                raise
        return client

    def _connect_resource(self, service):
        if self.env != "test" and settings.aws_accounts.get(self.env):
            self.ensure_credentials()
        try:
            resource = boto3.resource(service, region_name=self.region, **self.aws_credentials)
        except TypeError:
            if not self.aws_credentials:
                raise Exception(
                    "You have to login using AWSClient.login before referencing any of the clients or resources.")
            else:
                raise
        return resource
