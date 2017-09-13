import json
import shlex
from subprocess import call, check_output, Popen, PIPE

from ..ndla_utils import error_message


class Wt:
    def __init__(self):
        error_message("MUST CHECK INSTALLMENT OF WT")

    def remove_hook(self, name):
        call(shlex.split("wt rm " + name))

    def get_hook_names(self):
        hook_list_response = check_output(shlex.split("wt ls -o json"))
        hook_list = json.loads(hook_list_response)
        return [item.get('name') for item in hook_list]

    def get_hook_info(self, name):
        response = check_output(shlex.split("wt inspect --fetch-code -o json " + name))
        return json.loads(response)

    def create_hook(self, name, script, wt_compiler, auth0_extension, auth0_extension_name):
        command = shlex.split("wt create "
                              "--meta wt-compiler={} "
                              "--meta auth0-extension={} "
                              "--meta auth0-extension-name={} "
                              "--name {}".format(wt_compiler, auth0_extension, auth0_extension_name, name))

        p = Popen(command, stdin=PIPE)
        p.communicate(script)
