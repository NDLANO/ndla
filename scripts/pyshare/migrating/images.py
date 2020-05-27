from .MigrateCommand import MigrateCommand
from ..ApiClients.ImageApiInternClient import ImageApiInternClient
from ..ndla_utils import env_folders


class MigrateImages(MigrateCommand):
    from_env = None
    to_env = None

    @staticmethod
    def help():
        return "Migrate images between environments"

    def start(self):
        self.from_env = self.args.from_environment
        self.to_env = self.args.to_environment

        cli = ImageApiInternClient(self.from_env)

        images = cli.get_sorted_dump()
        import pdb;pdb.set_trace()

        return 0

    @staticmethod
    def add_args(parser):
        parser.description = MigrateImages.help()
        parser.add_argument("from_environment", help="Environment to migrate images from.")
        parser.add_argument("to_environment", help="Environment to migrate images to.")
        parser.add_argument("--dry-run", "-d", help="Don't modify anything", action="store_true")
        parser.add_argument("--output-file", "-f", help="File to output results to. Formatted as json.")

    @staticmethod
    def completion():
        return (
            env_folders(),
            env_folders()
        )
