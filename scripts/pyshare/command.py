from argparse import Namespace


class Command:
    def __init__(self, args: Namespace):
        self.args = args

    def start(self):
        pass

    @staticmethod
    def add_args(parser):
        pass

    @staticmethod
    def help():
        pass

    @staticmethod
    def example(prog: str):
        pass
