import json
import shlex
from subprocess import call, check_output, Popen, PIPE

from ..ndla_utils import warning_message, milestone_message, error_message


class Wt:
    last_verified_wt_version = '6.5.1'

    def __init__(self):
        try:
            installed_version = check_output(shlex.split("wt -v")).strip().decode("utf-8")
        except OSError as e:
            error_message("You don't seem to have WT installed. Please run the commands specified in the auth0 doc for the ndla account here:\n"
                          "https://manage.auth0.com/#/tenant/webtasks\n\n"
                          "It should look something like this:\n"
                          "npm install -g wt-cli\n"
                          "wt init --container \"ndla\" --url \"https://sandbox-eu.it.auth0.com\" --token \"A_VALID_TOKEN_FROM_THE_SITE_DOC\" -p \"ndla-eu\"")
            raise e

        wt_conf = {}
        profile_output = check_output(shlex.split("wt profile ls")).splitlines()

        if len([x for x in profile_output if x.startswith(b"Profile:")]) > 1:
            error_message("You seem to have more than one profile configured for wt. The script doesn't support that. Please make sure you only have the right one configured\n"
                          "Profile output:\n{}".format(check_output(shlex.split("wt profile ls"))))
            raise Exception

        for line in profile_output:
            if not line[0] == '*':
                values = line.decode("utf-8").split(': ')
                wt_conf[values[0].strip()] = values[1].strip()
        if not wt_conf['URL'] == 'https://sandbox-eu.it.auth0.com' or not wt_conf['Container'] == 'ndla':
            error_message("Your wt-cli seems to be configured wrong. Outputted profile data:\n"
                          "{}\n"
                          "Please delete all your profiles using 'wt profile nuke', and reconfigure using the commands specified in the auth0 doc for the ndla account here:\n"
                          "https://manage.auth0.com/#/tenant/webtasks\n\n"
                          "It should look something like this:\n"
                          "wt init --container \"ndla\" --url \"https://sandbox-eu.it.auth0.com\" --token \"A_VALID_TOKEN_FROM_THE_SITE_DOC\" -p \"ndla-eu\"".format(
                            check_output(shlex.split("wt profile ls"))))
            raise Exception

        if not installed_version == self.last_verified_wt_version:
            warning_message("You have WT version {} installed. The script is verified with version {}. If any trouble, please synchronize these...".format(
                installed_version, self.last_verified_wt_version))
        else:
            milestone_message("WT checked ok")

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
        p.communicate(bytes(script, "utf-8"))
