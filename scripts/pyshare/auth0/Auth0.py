import os
import subprocess

from .. import ndla_settings as settings
from ..ApiClientWithAuth import ApiClientWithAuth
from ..ndla_utils import cd, error_message


class Auth0(ApiClientWithAuth):
    secrets = None

    def __init__(self):
        self.__read_secrets()
        ApiClientWithAuth.__init__(self, self.secrets["AUTH0_MANAGEMENT_CLIENT_ID"], self.secrets["AUTH0_MANAGEMENT_CLIENT_SECRET"], "https://ndla.eu.auth0.com/api/v2/",
                                   "https://ndla.eu.auth0.com/")

    def __read_secrets(self):
        filepath = "scripts/pyshare/auth0/auth0_management_secrets.env"
        with cd(settings.ndla_deploy_path):
            try:
                content = subprocess.check_output("blackbox_cat {}".format(filepath), shell=True, stderr=open(os.devnull, 'w'), close_fds=True)
            except subprocess.CalledProcessError as e:
                error_message("Got error when trying to access blackbox. You have it installed? (see the Secrets section of ReadMe.md for details)")
                raise e
        self.secrets = dict(item.split("=") for item in content.decode("utf-8").splitlines())
