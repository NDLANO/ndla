from .terraform_base import TerraformCommand


class InitCommand(TerraformCommand):
    command_name = "init"

    @staticmethod
    def help() -> str:
        return "Initialize terraform state for the given environment"
