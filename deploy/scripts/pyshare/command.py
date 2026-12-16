from argparse import ArgumentParser, Namespace


class Command:
    def __init__(self, args: Namespace):
        self.args = args

    def start(self) -> None:
        pass

    @staticmethod
    def add_args(parser: ArgumentParser) -> None:
        pass

    @staticmethod
    def help() -> str:
        return ""

    @staticmethod
    def example(prog: str) -> str:
        return ""
