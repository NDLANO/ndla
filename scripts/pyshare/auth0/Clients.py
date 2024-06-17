import json
import pprint
from typing import Any

from .Auth0 import Auth0
import sys

from .internal.clients_models import ClientResponse
from .models import Auth0Client, auth0_config_from_config_file
from ..ndla_utils import confirm

from ..ndla_utils import warning_message, info_message, milestone_message, unified_diff


class ClientGrant:
    def __init__(self, grant_api: str, scope: list[Any], id_: str | None = None):
        self.grant_api = grant_api
        self.scope = scope or []
        self.id = id_

    def __repr__(self) -> str:
        return "(grant api: '{}', scope: '{}')".format(
            self.grant_api, list(map(str, set(self.scope)))
        )

    def __str__(self) -> str:
        return self.__repr__()

    def __eq__(self, other: Any) -> bool:
        return (
            isinstance(other, ClientGrant)
            and self.grant_api == other.grant_api
            and set(self.scope) == set(other.scope)
        )

    def __hash__(self) -> Any:
        return hash(self.__repr__())


class Clients:
    client_details: list[Auth0Client] = []
    kill_list_clients = None
    kill_list_client_grant = None
    registered_clients: list[ClientResponse] = []
    registered_client_grants: list[Any] = []

    def __init__(self, environment: str, auth0: Auth0, management_audience: str):
        self.auth0 = auth0
        self.env = environment
        self.management_audience = management_audience

    def config(self, dry_run: bool, verbose: bool) -> None:
        self.__read_clients_from_spec()
        self.__validate_client_names()
        self.__get_registered_info()
        self.kill_list_clients = self.__create_kill_list_clients()
        self.kill_list_client_grant = self.__create_kill_list_client_grant()

        for unwanted_client in self.kill_list_clients:
            warning_message("Deleting client '{}'".format(unwanted_client.name))
            if dry_run:
                info_message("--- Dry run, not doing anything ---")
            else:
                if not confirm(
                    "This will destroy '{}' and anyone dependent on it will have to alter their configuration. Be sure you know what you're doing. Continue?".format(
                        unwanted_client.name
                    ),
                    default=False,
                ):
                    milestone_message(
                        "Aborted deletion of '{}'".format(unwanted_client)
                    )
                    continue
                self.auth0.clients.delete(unwanted_client.client_id)
        for unwanted_client_grant in self.kill_list_client_grant:
            warning_message(
                "Deleting client_grant (client_id:{}, api_id:{})'".format(
                    unwanted_client_grant.get("client_id"),
                    unwanted_client_grant.get("audience"),
                )
            )
            if dry_run:
                info_message("--- Dry run, not doing anything ---")
            else:
                self.auth0.client_grants.delete(unwanted_client_grant.get("id"))

        self.__get_registered_info()

        for client in self.client_details:
            if not self.__client_exists(client) or not self.__client_correct(
                client, verbose
            ):
                milestone_message(
                    "Client '{}' is misconfigured. Reconfiguring it.".format(
                        client.name
                    )
                )
                if dry_run:
                    info_message("--- Dry run, not doing anything ---")
                else:
                    self.__update_info_from_specification(client)

    def __client_exists(self, client: Auth0Client) -> bool:
        if not self.__corresponding_registered_client(client):
            return False
        else:
            return True

    def __update_info_from_specification(self, client: Auth0Client) -> None:
        registered_client = self.__corresponding_registered_client(client)
        if not registered_client:
            registered_client = self.__create_client(client)
        self.__update_client_from_specification(client, registered_client.client_id)
        self.__update_client_grant_from_specification(
            client, registered_client.client_id
        )

    def __create_client(self, client: Auth0Client) -> ClientResponse:
        milestone_message("Client '{}' not found. Creating it.".format(client.name))
        self.auth0.clients.create(client.name)
        self.__get_registered_info()
        created = self.__corresponding_registered_client(client)
        if not created:
            raise Exception(
                f"Could not find Client '{client.name}' after creation. This seems like a bug."
            )
        return created

    def __update_client_from_specification(
        self, client: Auth0Client, client_id: str
    ) -> None:
        self.auth0.clients.update(
            client_id,
            client.jwt_lifetime_seconds,
            client.jwt_alg,
            client.description,
            client.app_type,
            client.token_endpoint_auth_method,
            client.callbacks.get(self.env, []),
            client.allowed_logout_urls.get(self.env, []),
            client.allowed_cors_origins,
            client.grant_types,
            client.allowed_web_origins.get(self.env, []),
            client.addons,
        )
        milestone_message("Updated client '{}'".format(client.name))

    def __update_client_grant_from_specification(
        self, client: Auth0Client, client_id: str
    ) -> None:
        registered_client_grants = self.__corresponding_registered_client_grants(
            client_id
        )
        for registered_client_grant in registered_client_grants:
            self.auth0.client_grants.delete(registered_client_grant.id)

        for client_grant in client.grants.get(self.env, []):
            self.auth0.client_grants.create(
                client_id, client_grant.grant_api, client_grant.scope
            )
        milestone_message("(Re)created client grant for '{}'".format(client.name))

    def __client_correct(self, client: Auth0Client, verbose: bool) -> bool:
        registered_client = self.__corresponding_registered_client(client)
        if not registered_client:
            return False

        app_type_matches = registered_client.app_type == client.app_type
        description_matches = registered_client.description == client.description
        jwt_lifetime_matches = (
            registered_client.jwt_configuration_lifetime_in_seconds
            == client.jwt_lifetime_seconds
        )
        jwt_alg_matches = registered_client.jwt_configuration_alg == client.jwt_alg
        callbacks_matches = set(registered_client.callbacks or []) == set(
            client.callbacks.get(self.env, [])
        )
        allowed_logout_urls_matches = set(
            registered_client.allowed_logout_urls or []
        ) == set(client.allowed_logout_urls.get(self.env, []))
        allowed_cors_origins_matches = set(
            registered_client.allowed_origins or []
        ) == set(client.allowed_cors_origins)
        grant_types_matches = set(registered_client.grant_types) == set(
            client.grant_types
        )
        allowed_web_origins_matches = set(registered_client.web_origins or []) == set(
            client.allowed_web_origins.get(self.env, [])
        )
        token_endpoint_auth_method_matches = (
            registered_client.token_endpoint_auth_method
            == client.token_endpoint_auth_method
        )

        registered_client_grants = self.__corresponding_registered_client_grants(
            registered_client.client_id
        )

        spec_grants = client.grants.get(self.env, [])
        client_grant_matches = registered_client_grants == set(
            ClientGrant(grant.grant_api, grant.scope, None) for grant in spec_grants
        )

        all_match = (
            description_matches
            and client_grant_matches
            and jwt_lifetime_matches
            and jwt_alg_matches
            and app_type_matches
            and callbacks_matches
            and allowed_logout_urls_matches
            and grant_types_matches
            and token_endpoint_auth_method_matches
            and allowed_cors_origins_matches
            and allowed_web_origins_matches
        )

        if verbose and not all_match:
            if not app_type_matches:
                self.__print_discrepancy(
                    client.name,
                    "App_type",
                    client.app_type,
                    registered_client.app_type,
                    verbose,
                )
            if not description_matches:
                self.__print_discrepancy(
                    client.name,
                    "Description",
                    client.description,
                    registered_client.description,
                    verbose,
                )
            if not jwt_lifetime_matches:
                self.__print_discrepancy(
                    client.name,
                    "Jwt_lifetime_seconds",
                    client.jwt_lifetime_seconds,
                    registered_client.jwt_configuration_lifetime_in_seconds,
                    verbose,
                )
            if not jwt_alg_matches:
                self.__print_discrepancy(
                    client.name,
                    "Jwt_alg",
                    client.jwt_alg,
                    registered_client.jwt_configuration_alg,
                    verbose,
                )
            if not callbacks_matches:
                self.__print_discrepancy(
                    client.name,
                    "Callbacks",
                    client.callbacks.get(self.env),
                    registered_client.callbacks,
                    verbose,
                )
            if not allowed_logout_urls_matches:
                self.__print_discrepancy(
                    client.name,
                    "Allowed_logout_urls",
                    client.allowed_logout_urls.get(self.env),
                    registered_client.allowed_logout_urls,
                    verbose,
                )
            if not allowed_cors_origins_matches:
                self.__print_discrepancy(
                    client.name,
                    "Allowed_cors_origins",
                    client.allowed_cors_origins,
                    registered_client.allowed_origins,
                    verbose,
                )
            if not grant_types_matches:
                self.__print_discrepancy(
                    client.name,
                    "Grant_types",
                    client.grant_types,
                    registered_client.grant_types,
                    verbose,
                )
            if not token_endpoint_auth_method_matches:
                self.__print_discrepancy(
                    client.name,
                    "Token_endpoint_auth_method",
                    client.token_endpoint_auth_method,
                    registered_client.token_endpoint_auth_method,
                    verbose,
                )
            if not client_grant_matches:
                self.__print_discrepancy(
                    client.name,
                    "Client_grants",
                    client.grants.get(self.env),
                    registered_client_grants,
                    verbose,
                )
            if not allowed_web_origins_matches:
                self.__print_discrepancy(
                    client.name,
                    "Allowed_web_origins",
                    client.allowed_web_origins.get(self.env),
                    registered_client.web_origins,
                    verbose,
                )

        return all_match

    def __print_discrepancy(
        self,
        client_name: str,
        value: str,
        specified: Any,
        registered: Any,
        verbose: int,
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

    def __corresponding_registered_client(
        self, client: Auth0Client
    ) -> ClientResponse | None:
        registered_client = [
            reg_client
            for reg_client in self.registered_clients
            if reg_client.name == client.name
        ]
        if not registered_client:
            return None
        else:
            return registered_client[0]

    def __corresponding_registered_client_grants(
        self, client_id: str
    ) -> set[ClientGrant]:
        registered_grants = set()
        for grant in self.registered_client_grants:
            if grant.get("client_id") != client_id:
                continue
            registered_grants.add(
                ClientGrant(grant["audience"], grant["scope"], grant["id"])
            )
        return registered_grants

    def __get_registered_info(self) -> None:
        self.registered_clients = self.auth0.clients.get_all()
        self.registered_client_grants = self.auth0.client_grants.get_all()

    def __read_clients_from_spec(self) -> None:
        spec = list(auth0_config_from_config_file().clients.values())
        self.client_details = []

        for client in spec:
            client_grants = client.grants.get(self.env, [])
            callbacks = client.callbacks.get(self.env, [])
            allowed_logout_urls = client.allowed_logout_urls.get(self.env, [])

            if not client_grants and not callbacks and not allowed_logout_urls:
                info_message(
                    f"Client with name {client.name} has not grants, callback urls, or allowed logout urls for environment {self.env}. Skipping"
                )
                continue

            self.client_details.append(client)

    def __validate_client_names(self) -> None:
        for client in self.client_details:
            if " " in client.name:
                raise Exception(
                    "Client name is not allowed to contain blanks. ({})".format(
                        client.name
                    )
                )

    def __create_kill_list_clients(self) -> list[ClientResponse]:
        default_clients = ["All Applications", "Default App"]  # Should not be killed
        client_spec_names = [client.name for client in self.client_details]

        registered_clients = self.auth0.clients.get_all(fields=["name", "client_id"])

        deletable_clients = [
            client
            for client in registered_clients
            if client.name not in default_clients
            and client.name not in client_spec_names
        ]

        return deletable_clients

    def __create_kill_list_client_grant(self) -> list[Any]:
        deletable_client_grant = []
        client_ids = [reg_client.client_id for reg_client in self.registered_clients]
        audience_ids = [
            client_grant.grant_api
            for client_detail in self.client_details
            for client_grant in client_detail.grants.get(self.env, [])
        ]
        audience_ids.append(
            self.management_audience
        )  # Management api, should not be killed
        for client_grant in self.registered_client_grants:
            if (
                client_grant.get("client_id") not in client_ids
                or client_grant.get("audience") not in audience_ids
            ):
                deletable_client_grant.append(client_grant)
        return deletable_client_grant

    def print_config(self) -> None:
        clients_response = self.auth0.clients.get_all()
        print("Clients:")
        print(json.dumps(clients_response))

        grant_response = self.auth0.client_grants.get_all()
        print()
        print("Client grant:")
        print(json.dumps(grant_response))
