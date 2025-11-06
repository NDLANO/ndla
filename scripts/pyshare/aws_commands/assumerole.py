from ..command import Command
from ..ndla_boto3 import AWSClient


class AssumeRoleCommand(Command):
    @staticmethod
    def help() -> str:
        return "Print AWS assume-role environment variables"

    def start(self) -> None:
        with AWSClient(self.args.env) as client:
            for key, val in client.env_vars.items():
                print(f"export {key}={val}")
