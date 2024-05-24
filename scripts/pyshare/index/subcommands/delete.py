from .build import BuildIndex


class DeleteIndexes(BuildIndex):
    delete = True

    @staticmethod
    def help():
        return (
            "Delete all indexes for the given component in the specified environment."
        )
