import json

import yaml
from fabric.contrib.console import confirm

from .. import ndla_settings as settings
from ..ndla_utils import warning_message, info_message, milestone_message


class APIDetail:
    def __init__(self, name, identifier):
        self.name = name
        self.identifier = identifier
        self.signing_alg = "RS256"
        self.skip_consent_for_verifiable_first_party_clients = True
        self.allow_offline_access = False
        self.token_lifetime = 86400
        self.scopes = []

    def __str__(self):
        return "{}, {}, {}, {}, {}, {}, {}".format(self.name, self.identifier, self.signing_alg, self.skip_consent_for_verifiable_first_party_clients, self.allow_offline_access,
                                                   self.token_lifetime, self.scopes)


class APIs:
    apis_url = "api/v2/resource-servers"
    auth0 = None
    api_specs = []
    kill_list = None
    registered_apis = []

    def __init__(self, auth0):
        self.auth0 = auth0

    def config(self, dry_run, verbose):
        self.__read_apis_from_spec(settings.auth0_config_file)
        self.__get_registered_info()
        self.kill_list = self.__create_kill_list()

        for unwanted_api in self.kill_list:
            warning_message("Deleting api '{}'".format(unwanted_api.get('name')))
            if dry_run:
                info_message("--- Dry run, not doing anything ---")
            else:
                if not confirm("This will destroy '{}' and anyone dependent on it will have to alter their configuration. Be sure you know what you're doing. Continue?".format(
                        unwanted_api.get('name')), default=False):
                    milestone_message("Aborted deletion of '{}'".format(unwanted_api))
                    continue
                self.auth0.delete("{}/{}".format(self.apis_url, unwanted_api.get('id')))

        self.__get_registered_info()

        for api in self.api_specs:
            if not self.__api_exists(api) or not self.__api_correct(api, verbose):
                milestone_message("API '{}' is misconfigured. Reconfiguring it.".format(api.name))
                if dry_run:
                    info_message("--- Dry run, not doing anything ---")
                else:
                    self.__update_info_from_specification(api)

    def __api_exists(self, api):
        if not self.__corresponding_registered_api(api):
            return False
        else:
            return True

    def __update_info_from_specification(self, api):
        registered_api = self.__corresponding_registered_api(api)
        if not registered_api:
            registered_api = self.__create_api(api)
        self.__update_api_from_specification(api, registered_api.get('identifier'))

    def __create_api(self, api):
        milestone_message("API '{}' not found. Creating it.".format(api.name))
        create_response = self.auth0.post("{}".format(self.apis_url), {"identifier": api.identifier, "name": api.name})
        if not create_response.status_code == 201:
            raise Exception("Error creating api '{}'. Received status {} and response {}".format(
                api.name, create_response.status_code, create_response.json()))
        self.__get_registered_info()
        return self.__corresponding_registered_api(api)

    def __update_api_from_specification(self, api, identifier):
        update_api_response = self.auth0.patch("{}/{}".format(self.apis_url, identifier),
                                               {
                                                   "name": api.name,
                                                   "signing_alg": api.signing_alg,
                                                   "skip_consent_for_verifiable_first_party_clients": api.skip_consent_for_verifiable_first_party_clients,
                                                   "allow_offline_access": api.allow_offline_access,
                                                   "token_lifetime": api.token_lifetime,
                                                   "scopes": api.scopes
                                               })
        if not update_api_response.status_code == 200:
            raise Exception("Error updating API '{}'. Received status {} and response {}".format(
                api.name, update_api_response.status_code, update_api_response.json()))
        milestone_message("Updated API '{}'".format(api.name))

    def __api_correct(self, api, verbose=False):
        if not self.__api_exists(api):
            return False
        registered_api = self.__corresponding_registered_api(api)

        name_matches = registered_api.get("name") == api.name
        signing_alg_matches = registered_api.get("signing_alg") == api.signing_alg
        skip_consent_matches = registered_api.get("skip_consent_for_verifiable_first_party_clients") == api.skip_consent_for_verifiable_first_party_clients
        allow_offline_access_matches = registered_api.get("allow_offline_access") == api.allow_offline_access
        token_lifetime_matches = registered_api.get("token_lifetime") == api.token_lifetime
        scopes_matches = registered_api.get("scopes") == api.scopes

        all_match = name_matches and signing_alg_matches and skip_consent_matches and allow_offline_access_matches and token_lifetime_matches and scopes_matches

        if verbose and not all_match:
            if not name_matches:
                self.__print_discrepancy("Name", api.name, registered_api.get("name"))
            if not signing_alg_matches:
                self.__print_discrepancy("Signing_alg", api.signing_alg, registered_api.get("signing_alg"))
            if not skip_consent_matches:
                self.__print_discrepancy("Skip_consent_for_verifiable_first_party_clients", api.skip_consent_for_verifiable_first_party_clients,
                                         registered_api.get("skip_consent_for_verifiable_first_party_clients"))
            if not allow_offline_access_matches:
                self.__print_discrepancy("Allow_offline_access", api.allow_offline_access, registered_api.get("allow_offline_access"))
            if not token_lifetime_matches:
                self.__print_discrepancy("Token_lifetime", api.token_lifetime, registered_api.get("token_lifetime"))
            if not scopes_matches:
                self.__print_discrepancy("Scopes", api.scopes, registered_api.get("scopes"))
        return all_match

    def __print_discrepancy(self, value, specified, registered):
        print("{} misconfigured.\nRegistered value: \n{}\nSpecified value: \n{}".format(value, registered, specified))

    def __corresponding_registered_api(self, api):
        registered_api = [reg_api for reg_api in self.registered_apis if reg_api.get("name") == api.name]
        if not registered_api:
            return None
        else:
            return registered_api[0]

    def __get_registered_info(self):
        registered_apis_response = self.auth0.get("{}".format(self.apis_url))
        if not registered_apis_response.status_code == 200:
            raise Exception("Error getting registered apis. Received status {} and response {}".format(
                registered_apis_response.status_code, registered_apis_response.json()))
        self.registered_apis = registered_apis_response.json()

    def __read_apis_from_spec(self, file):
        with open(file, 'r') as stream:
            yml = yaml.load(stream)
            if yml and yml["api"]:
                api = dict(yml["api"])
                name = api.get("name")
                identifier = api.get("identifier")
                self.api_specs.append(APIDetail(name, identifier))

    def __create_kill_list(self):
        default_apis = ['Auth0 Management API']  # Should not be killed
        api_spec_names = [api.name for api in self.api_specs]

        registered_apis_response = self.auth0.get("{}".format(self.apis_url))
        if not registered_apis_response.status_code == 200:
            raise Exception("Error getting registered apis. Received status {} and response {}".format(
                registered_apis_response.status_code, registered_apis_response.json()))

        deletable_apis = [api for api in registered_apis_response.json() if
                          not api.get('name') in default_apis and not api.get('name') in api_spec_names]

        return deletable_apis

    def print_config(self):
        apis_response = self.auth0.get(self.apis_url).json()
        print
        print "Apis:"
        print json.dumps(apis_response)
