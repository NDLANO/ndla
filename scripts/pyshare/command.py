class Command:
    def __init__(self, args):
        self.args = args

    def start(self):
        pass

    @staticmethod
    def add_args(parser):
        pass

    @staticmethod
    def help():
        pass
