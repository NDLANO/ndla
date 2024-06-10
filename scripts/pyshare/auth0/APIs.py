import json
import pprint
import sys
from typing import cast, Any

from ruamel import yaml

from .Auth0 import Auth0
from .. import ndla_settings as settings
from ..ndla_utils import confirm
from ..ndla_utils import warning_message, info_message, milestone_message, unified_diff


class APIDetail:
    def __init__(
        self,
        name: str | None,
        identifier: str | None,
        scopes: list[dict[str, Any]],
        token_exp: int | None,
        token_exp_browser: int | None,
    ):
        self.name = name
        self.identifier = identifier
        self.signing_alg = "RS256"
        self.skip_consent_for_verifiable_first_party_clients = True
        self.allow_offline_access = False
        self.token_lifetime = token_exp or 1800
        self.token_lifetime_for_web = token_exp_browser or 600
        self.scopes = scopes
        self.enforce_policies = True  # Enables RBAC
        self.token_dialect = (
            "access_token_authz"  # Is used to add permissions in the Access Token
        )

    def __str__(self) -> str:
        return "{}, {}, {}, {}, {}, {}, {}, {}".format(
            self.name,
            self.identifier,
            self.signing_alg,
            self.skip_consent_for_verifiable_first_party_clients,
            self.allow_offline_access,
            self.token_lifetime,
            self.token_lifetime_for_web,
            self.scopes,
        )


class APIs:
    kill_list = None
    registered_apis: list[Any] = []

    def __init__(self, auth0: Auth0):
        self.auth0 = auth0

    def config(self, dry_run: bool, verbose: bool) -> None:
        api_specs = self.__read_apis_from_spec(settings.auth0_config_file)
        self.__get_registered_info()
        self.kill_list = self.__create_kill_list(api_specs)

        for unwanted_api in self.kill_list:
            warning_message("Deleting api '{}'".format(unwanted_api.get("name")))
            if dry_run:
                info_message("--- Dry run, not doing anything ---")
            else:
                if not confirm(
                    "This will destroy '{}' and anyone dependent on it will have to alter their configuration. Be sure you know what you're doing. Continue?".format(
                        unwanted_api.get("name")
                    ),
                    default=False,
                ):
                    milestone_message("Aborted deletion of '{}'".format(unwanted_api))
                    continue
                self.auth0.resource_server.delete(unwanted_api.get("id"))

        self.__get_registered_info()

        for api in api_specs:
            if not self.__api_exists(api) or not self.__api_correct(api, verbose):
                milestone_message(
                    "API '{}' is misconfigured. Reconfiguring it.".format(api.name)
                )
                if dry_run:
                    info_message("--- Dry run, not doing anything ---")
                else:
                    self.__update_info_from_specification(api)

    def __api_exists(self, api: APIDetail) -> bool:
        return self.__corresponding_registered_api(api) is not None

    def __update_info_from_specification(self, api: APIDetail) -> None:
        registered_api = self.__corresponding_registered_api(api)
        if not registered_api:
            registered_api = cast(dict[Any, Any], self.__create_api(api))
        self.__update_api_from_specification(api, registered_api["identifier"])

    def __create_api(self, api: APIDetail) -> dict[Any, Any] | None:
        milestone_message("API '{}' not found. Creating it.".format(api.name))
        self.auth0.resource_server.create(api.identifier, api.name)
        self.__get_registered_info()
        return self.__corresponding_registered_api(api)

    def __update_api_from_specification(self, api: APIDetail, identifier: str) -> None:
        self.auth0.resource_server.update(
            identifier,
            api.name,
            api.signing_alg,
            api.skip_consent_for_verifiable_first_party_clients,
            api.allow_offline_access,
            api.token_lifetime,
            api.token_lifetime_for_web,
            api.scopes,
            api.enforce_policies,
            api.token_dialect,
        )
        milestone_message("Updated API '{}'".format(api.name))

    def __api_correct(self, api: APIDetail, verbose: bool) -> bool:
        if not self.__api_exists(api):
            return False
        registered_api = self.__corresponding_registered_api(api)

        if not registered_api:
            return False

        name_matches = registered_api.get("name") == api.name
        signing_alg_matches = registered_api.get("signing_alg") == api.signing_alg
        skip_consent_matches = (
            registered_api.get("skip_consent_for_verifiable_first_party_clients")
            == api.skip_consent_for_verifiable_first_party_clients
        )
        allow_offline_access_matches = (
            registered_api.get("allow_offline_access") == api.allow_offline_access
        )
        token_lifetime_matches = (
            registered_api.get("token_lifetime") == api.token_lifetime
        )
        token_lifetime_for_web_matches = (
            registered_api.get("token_lifetime_for_web") == api.token_lifetime_for_web
        )
        scopes_matches = registered_api.get("scopes") == api.scopes
        enforce_policies_matches = (
            registered_api.get("enforce_policies") == api.enforce_policies
        )
        token_dialect_matches = registered_api.get("token_dialect") == api.token_dialect

        all_match = (
            name_matches
            and signing_alg_matches
            and skip_consent_matches
            and allow_offline_access_matches
            and token_lifetime_matches
            and token_lifetime_for_web_matches
            and scopes_matches
            and enforce_policies_matches
            and token_dialect_matches
        )

        if verbose and not all_match:
            if not name_matches:
                self.__print_discrepancy(
                    "Name", api.name, registered_api.get("name"), verbose
                )
            if not signing_alg_matches:
                self.__print_discrepancy(
                    "Signing_alg",
                    api.signing_alg,
                    registered_api.get("signing_alg"),
                    verbose,
                )
            if not skip_consent_matches:
                self.__print_discrepancy(
                    "Skip_consent_for_verifiable_first_party_clients",
                    api.skip_consent_for_verifiable_first_party_clients,
                    registered_api.get(
                        "skip_consent_for_verifiable_first_party_clients"
                    ),
                    verbose,
                )
            if not allow_offline_access_matches:
                self.__print_discrepancy(
                    "Allow_offline_access",
                    api.allow_offline_access,
                    registered_api.get("allow_offline_access"),
                    verbose,
                )
            if not token_lifetime_matches:
                self.__print_discrepancy(
                    "Token_lifetime",
                    api.token_lifetime,
                    registered_api.get("token_lifetime"),
                    verbose,
                )
            if not token_lifetime_for_web_matches:
                self.__print_discrepancy(
                    "Token_lifetime_for_web",
                    api.token_lifetime_for_web,
                    registered_api.get("token_lifetime_for_web"),
                    verbose,
                )
            if not scopes_matches:
                self.__print_discrepancy(
                    "Scopes", api.scopes, registered_api.get("scopes"), verbose
                )
            if not token_dialect_matches:
                self.__print_discrepancy(
                    "Enforce_policies",
                    api.enforce_policies,
                    registered_api.get("enforce_policies"),
                    verbose,
                )
            if not token_dialect_matches:
                self.__print_discrepancy(
                    "Token_dialect",
                    api.token_dialect,
                    registered_api.get("token_dialect"),
                    verbose,
                )
        return all_match

    def __print_discrepancy(
        self, value: str, specified: Any, registered: Any, verbose: bool
    ) -> None:
        print("{} misconfigured.".format(value))

        if verbose > 1:
            print(
                (
                    "Registered value: \n{}\nSpecified value: \n{}".format(
                        registered, specified
                    )
                )
            )
        elif verbose > 0:
            spec_str = pprint.pformat(specified) + "\n"
            regi_str = pprint.pformat(registered) + "\n"
            print("Registered / Specified diff:")
            d = unified_diff(
                regi_str.splitlines(keepends=True),
                spec_str.splitlines(keepends=True),
                value,
            )
            sys.stdout.writelines(d)
            print()

    def __corresponding_registered_api(self, api: APIDetail) -> dict[Any, Any] | None:
        registered_api = [
            reg_api
            for reg_api in self.registered_apis
            if reg_api.get("name") == api.name
        ]
        if not registered_api:
            return None
        else:
            return cast(dict[Any, Any], registered_api[0])

    def __get_registered_info(self) -> None:
        self.registered_apis = self.auth0.resource_server.get_all()

    def __read_apis_from_spec(self, file: str) -> list[APIDetail]:
        apis = []
        with open(file, "r") as stream:
            yml = yaml.safe_load(stream)
            if yml and yml["api"]:
                api = dict(yml["api"])
                name = api.get("name")
                identifier = api.get("identifier")
                scopes = [
                    {"value": scope_name, "description": description}
                    for scope_name, description in api.get("scopes", {}).items()
                ]
                token_exp = api.get("token_expiration")
                token_exp_browser = api.get("token_expiration_browser_flows")
                apis.append(
                    APIDetail(name, identifier, scopes, token_exp, token_exp_browser)
                )
        return apis

    def __create_kill_list(self, api_specs: list[APIDetail]) -> list[Any]:
        default_apis = ["Auth0 Management API"]  # Should not be killed
        api_spec_names = [api.name for api in api_specs]

        registered_apis_response = self.auth0.resource_server.get_all()
        deletable_apis = [
            api
            for api in registered_apis_response
            if api.get("name") not in default_apis
            and api.get("name") not in api_spec_names
        ]

        return deletable_apis

    def print_config(self) -> None:
        apis_response = self.auth0.resource_server.get_all()
        print()
        print("Apis:")
        print(json.dumps(apis_response))
