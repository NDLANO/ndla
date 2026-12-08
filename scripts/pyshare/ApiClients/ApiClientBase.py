import math
import time
from multiprocessing.dummy import Pool
from typing import Any, cast

from requests import Response
from ruamel.yaml.main import YAML
from typing_extensions import Self

from .. import ndla_settings as settings
from ..ApiClientWithAuth import ApiClientWithAuth
from ..kubectl import Pods
from ..ndla_settings import auth0_config_file, runtime_env
from ..ndla_utils import error_message, info_message, milestone_message, warning_message


def _get_auth0_tenant(env: str) -> dict[str, str]:
    with open(auth0_config_file, "r") as f:
        yaml = YAML(typ="safe", pure=True)
        tenants = yaml.load(f)["tenants"]
    tenant = tenants.get(env) or tenants.get("test")
    return cast(dict[str, str], tenant)


def _get_component_base_url(env: str, component_name: str) -> str:
    return f"http://{component_name}"


class ApiClientBase(ApiClientWithAuth):
    def __init__(self, env: str):
        auth0_tenant = _get_auth0_tenant(env)
        if env == "local" and not settings.is_kubernetes:
            base_url = "http://localhost"
        elif env == runtime_env:
            base_url = _get_component_base_url(
                env, "kgateway-internal.kgateway-system.svc.cluster.local"
            )
        elif env != "prod":
            base_url = "https://api.{}.ndla.no".format(env)
        else:
            base_url = "https://api.ndla.no"

        import_client_id, import_client_secret = settings.import_client_creds(env)
        ApiClientWithAuth.__init__(
            self,
            auth0_tenant["base_url"],
            import_client_id,
            import_client_secret,
            "ndla_system",
            base_url,
        )


class InternApiClientBase(ApiClientWithAuth):
    dump_params: dict[str, str] = {}
    default_content_type: str

    def __init__(
        self,
        env: str,
        component_name: str,
        dest_port: int = 80,
        local_port: int = 30002,
    ):
        self.env = env
        self.component_name = component_name

        self.remote_port = local_port if env == "local" else dest_port
        # Base url if local env. Updated if starting a tunnel.
        self.__host = "http://localhost:{}".format(self.remote_port)
        self.__tunnel_started = False
        self.tunnel: Pods.PortForward | None = None

        if env == "local" and not settings.is_kubernetes:
            self.__needs_tunnel = False
        elif env != runtime_env:
            self.__needs_tunnel = True
            self.__make_sure_tunnel_started()
        else:
            self.__host = _get_component_base_url(self.env, component_name)
            self.__needs_tunnel = False

        auth0_tenant = _get_auth0_tenant(env)
        import_client_id, import_client_secret = settings.import_client_creds(env)
        base = self.base_url or self.__host
        ApiClientWithAuth.__init__(
            self,
            auth0_tenant["base_url"],
            import_client_id,
            import_client_secret,
            "ndla_system",
            base,
        )

    def __setup_tunnel(self) -> Pods.PortForward:
        tunnel = Pods.PortForward(self.env, self.component_name, self.remote_port)
        return tunnel

    def __start_tunnel(self) -> None:
        self.tunnel = self.__setup_tunnel()
        self.tunnel.start()
        self.__tunnel_started = True
        self._set_base_url(f"http://localhost:{self.tunnel.local_bind_port}")

    def __enter__(self) -> Self:
        self.__make_sure_tunnel_started()
        return self

    def __exit__(self, exc_type: Any, exc_val: Any, exc_tb: Any) -> None:
        if self.tunnel:
            self.tunnel.__exit__(exc_type, exc_val, exc_tb)
            self.__tunnel_started = False

    def __make_sure_tunnel_started(self) -> None:
        if self.__needs_tunnel and not self.__tunnel_started:
            self.__start_tunnel()

    def post(
        self,
        path: str,
        data: dict[Any, Any] | None = None,
        timeout: int | float | None = None,
        params: dict[Any, Any] | None = None,
        headers: dict[Any, Any] = {},
        files: Any | None = None,
    ) -> Response:
        self.__make_sure_tunnel_started()
        return super(InternApiClientBase, self).post(
            path, data, timeout, params, headers, files
        )

    def get(
        self,
        path: str,
        params: dict[Any, Any] | None = None,
        headers: dict[Any, Any] = {},
    ) -> Response:
        self.__make_sure_tunnel_started()
        return super(InternApiClientBase, self).get(path, params, headers)

    def patch(
        self, path: str, data: dict[Any, Any] | None, headers: dict[Any, Any] = {}
    ) -> Response:
        self.__make_sure_tunnel_started()
        return super(InternApiClientBase, self).patch(path, data, headers)

    def delete(
        self,
        path: str,
        data: dict[Any, Any] | None = None,
        headers: dict[Any, Any] = {},
    ) -> Response:
        self.__make_sure_tunnel_started()
        return super(InternApiClientBase, self).delete(path, data, headers)

    def put(
        self,
        path: str,
        data: dict[Any, Any],
        timeout: int | float | None = None,
        params: dict[Any, Any] | None = None,
        headers: dict[Any, Any] = {},
    ) -> Response:
        self.__make_sure_tunnel_started()
        return super(InternApiClientBase, self).put(
            path, data, timeout, params, headers
        )

    def get_dump(self, page: int, page_size: int, content_type: str) -> Response:
        params = {"page": page, "page-size": page_size, **self.dump_params}

        res = self.get(f"/intern/dump/{content_type}/", params=params)

        if res.status_code == 200:
            info_message(
                f"Fetched page {page} of {content_type}'s with page size of {page_size} successfully!"
            )
        else:
            warning_message(
                f"Failed fetched page {page} of {content_type}'s with page size of {page_size}, got code: {res.status_code}"
            )
        return res

    def get_single_dump(
        self, res_id: int, content_type: str | None = None
    ) -> dict[Any, Any]:
        ct = content_type or self.default_content_type
        res = self.get(f"/intern/dump/{ct}/{res_id}")
        if res.status_code == 200:
            info_message(f"Fetched {ct} with id '{res_id}' successfully!")
        else:
            warning_message(
                f"Failed to fetch {ct} with id '{res_id}', got code: {res.status_code}"
            )
        return cast(dict[Any, Any], res.json())

    def get_entire_dump(
        self, content_type: str, page_size: int = 1000
    ) -> list[dict[Any, Any]] | None:
        start_time = time.time()
        initial_response = self.get_dump(0, 0, content_type)

        if initial_response.status_code != 200:
            error_message(
                f"Something went wrong when fetching initial {content_type} dump."
            )
            if initial_response.status_code == 404:
                error_message(
                    f"Could not find /intern/dump/{content_type}/ endpoint, make sure correct version is deployed in {self.env}"
                )
            return None

        total_count = initial_response.json().get("totalCount", 0)
        if total_count < 1:
            warning_message(
                f"Total {content_type} count in {self.env} was < 1. There could be something wrong. Are there any {content_type}'s?"
            )
            return None

        num_pages_to_fetch = math.ceil(total_count / page_size)
        milestone_message(
            f"Fetching all {total_count} {content_type}'s in {num_pages_to_fetch} pages with a page size of {page_size}, this could take some time..."
        )

        p = Pool(min(num_pages_to_fetch, 20))
        results = p.map(
            lambda x: self.get_dump(x, page_size, content_type),
            range(1, num_pages_to_fetch + 1),
        )

        status_codes = set([x.status_code for x in results])
        if status_codes != {200}:
            return None

        nested = [res.json().get("results", []) for res in results]
        flattened = [item for sublist in nested for item in sublist]

        # Filter out duplicates. Some edge cases cause some dumps to appear on multiple pages.
        seen_ids = set()
        unique = []
        for x in flattened:
            x_id = x["id"]
            if x_id not in seen_ids:
                seen_ids.add(x_id)
                unique.append(x)
            else:
                warning_message(
                    f"Found duplicate {content_type} with id {x_id} in dump, filtering out duplicate..."
                )

        milestone_message(
            f"Successfully got dump of {len(unique)} {content_type}'s in {time.time() - start_time}!"
        )
        return unique

    def get_sorted_dump(
        self, content_type: str | None = None, page_size: int = 1000
    ) -> list[dict[Any, Any]]:
        ct = content_type or self.default_content_type
        dump = self.get_entire_dump(ct, page_size) or []
        s = sorted(dump, key=lambda x: x.get("id", 0))
        return s

    def post_dump(
        self, dump: dict[Any, Any], content_type: str | None = None
    ) -> Response:
        ct = content_type or self.default_content_type
        return self.post(f"/intern/dump/{ct}/", data=dump)
