from .tofu_base import TofuCommand


class InitCommand(TofuCommand):
    command_name = "init"

    @staticmethod
    def help() -> str:
        return "Initialize OpenTofu state for the given environment"
