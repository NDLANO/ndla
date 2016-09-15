import awscli.customizations.codedeploy.push

from ndla_boto3 import AWSClient

__all__ = ['AWSClient']


class Bunch:
    def __init__(self, **kwds):
        self.__dict__.update(kwds)


class Push(awscli.customizations.codedeploy.push.Push):
    def __init__(self):
        AWSClient().login()
        self.s3 = AWSClient().s3

    def push(self, source, bucket, key):
        params = Bunch(bucket=bucket, key=key)

        with self._compress(
                source
        ) as bundle:
            self._upload_to_s3(params, bundle)
