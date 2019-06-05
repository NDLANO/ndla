import yaml
from .. import ndla_settings as settings
from ..ApiClientWithAuth import ApiClientWithAuth
from ..ssh_utils import NDLASSHTunnel
from ..ndla_settings import runtime_env, auth0_config_file
from ..kubectl import Pods


def _get_auth0_tenant(env):
    with open(auth0_config_file, "r") as f:
        tenants = yaml.load(f)["tenants"]
    return tenants.get(env) or tenants.get("test")


def _get_component_base_url(env, component_name):
    def __k8s():
        return f"http://{component_name}"

    def __ec2():
        return f"http://{component_name}.ndla-local"

    if settings.env_is_k8s_enabled(env):
        return __k8s()
    else:
        return __ec2()


class ApiClientBase(ApiClientWithAuth):
    def __init__(self, env):
        auth0_tenant = _get_auth0_tenant(env)
        if env == "local" or env == runtime_env:
            base_url = _get_component_base_url(env, "api-gateway")
        elif env != "prod":
            base_url = "https://{}.api.ndla.no".format(env)
        else:
            base_url = "https://api.ndla.no"

        import_client_id, import_client_secret = settings.import_client_creds(env)
        ApiClientWithAuth.__init__(self, auth0_tenant["base_url"], import_client_id, import_client_secret,
                                   "ndla_system", base_url)


class InternApiClientBase(ApiClientWithAuth):
    def __init__(self, env, component_name, dest_port=80, local_port=30002):
        self.env = env
        self.component_name = component_name

        self.remote_port = local_port if env == "local" else dest_port
        # Base url if local env. Updated if starting a tunnel.
        self.__host = "http://localhost:{}".format(self.remote_port)
        self.__tunnel_started = False
        self.tunnel = None

        if env == "local":
            self.__needs_tunnel = False
        elif env != runtime_env:
            self.__needs_tunnel = True
            self.__make_sure_tunnel_started()
        else:
            self.__host = _get_component_base_url(self.env, component_name)
            self.__needs_tunnel = False

        auth0_tenant = _get_auth0_tenant(env)
        import_client_id, import_client_secret = settings.import_client_creds(env)
        ApiClientWithAuth.__init__(
            self, auth0_tenant["base_url"],
            import_client_id,
            import_client_secret,
            "ndla_system",
            self.base_url or self.__host
        )

    def __setup_tunnel(self):
        def k8s__setup_tunnel():
            tunnel = Pods.PortForward(self.env, self.component_name, self.remote_port)
            return tunnel

        def ec2__setup_tunnel():
            tunnel = NDLASSHTunnel(self.env, self.component_name, "localhost", self.remote_port)
            return tunnel

        if settings.env_is_k8s_enabled(self.env):
            return k8s__setup_tunnel()
        else:
            return ec2__setup_tunnel()

    def __start_tunnel(self):
        self.tunnel = self.__setup_tunnel()
        self.tunnel.__enter__()
        self.__tunnel_started = True
        self._set_base_url(f"http://localhost:{self.tunnel.local_bind_port}")

    def __enter__(self):
        self.__make_sure_tunnel_started()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        if self.tunnel:
            self.tunnel.__exit__(exc_type, exc_val, exc_tb)
            self.__tunnel_started = False

    def __make_sure_tunnel_started(self):
        if self.__needs_tunnel and not self.__tunnel_started:
            self.__start_tunnel()

    def post(self, path, data=None, timeout=None, params=None, files=None):
        self.__make_sure_tunnel_started()
        return super(InternApiClientBase, self).post(path, data, timeout, params, files)

    def get(self, path, params=None):
        self.__make_sure_tunnel_started()
        return super(InternApiClientBase, self).get(path, params)

    def patch(self, path, data):
        self.__make_sure_tunnel_started()
        return super(InternApiClientBase, self).patch(path, data)

    def delete(self, path):
        self.__make_sure_tunnel_started()
        return super(InternApiClientBase, self).delete(path)

    def put(self, path, data, timeout=None):
        self.__make_sure_tunnel_started()
        return super(InternApiClientBase, self).put(path, data, timeout)
