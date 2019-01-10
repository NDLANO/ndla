import yaml
from .. import ndla_settings as settings
from ..ApiClientWithAuth import ApiClientWithAuth
from ..ssh_utils import NDLASSHTunnel
from ..ndla_settings import runtime_env, auth0_config_file


def _get_auth0_tenant(env):
    with open(auth0_config_file, "r") as f:
        tenants = yaml.load(f)["tenants"]
    return tenants.get(env) or tenants.get("test")


class ApiClientBase(ApiClientWithAuth):
    def __init__(self, env):
        auth0_tenant = _get_auth0_tenant(env)
        if env == "local" or env == runtime_env:
            base_url = "http://api-gateway.ndla-local"
        elif env != "prod":
            base_url = "https://{}.api.ndla.no".format(env)
        else:
            base_url = "https://api.ndla.no"

        import_client_id, import_client_secret = settings.import_client_creds(env)
        ApiClientWithAuth.__init__(self, auth0_tenant["base_url"], import_client_id, import_client_secret, "ndla_system", base_url)


class InternApiClientBase(ApiClientWithAuth):
    def __init__(self, env, component_name, dest_port=80, local_port=30002):
        remote_port = dest_port if env != "local" else local_port

        self.__host = "http://localhost:{}".format(remote_port)
        if env == "local":
            self.__tunnel = None
        elif env != runtime_env:
            self.__tunnel = NDLASSHTunnel(env, component_name, "localhost", remote_port)
            self.__tunnel_started = False
        else:
            self.__host = "http://{}.ndla-local".format(component_name)
            self.__tunnel = None

        auth0_tenant = _get_auth0_tenant(env)
        import_client_id, import_client_secret = settings.import_client_creds(env)
        ApiClientWithAuth.__init__(self, auth0_tenant["base_url"], import_client_id, import_client_secret, "ndla_system", self.__host)

    def __start_tunnel(self):
        self.__tunnel_started = True
        self.__tunnel.start()
        self._set_base_url("http://localhost:{}".format(self.__tunnel.local_bind_port))

    def __enter__(self):
        if self.__tunnel:
            self.__start_tunnel()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        if self.__tunnel:
            self.__tunnel.finish()

    def __make_sure_tunnel_started(self):
        if self.__tunnel and not self.__tunnel_started:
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

    def put(self, path, data):
        self.__make_sure_tunnel_started()
        return super(InternApiClientBase, self).put(path, data)
