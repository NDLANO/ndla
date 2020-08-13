class SubCommand:
    def __init__(self, args):
        self.args = args

    @staticmethod
    def completion():
        pass

    @staticmethod
    def add_args(parser):
        pass

    @staticmethod
    def help():
        pass

