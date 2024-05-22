import ruamel.yaml as yaml


class PluginManager:
    def __init__(self, env, uuids, data):
        self.env = env
        self.plugins_data = data
        self.uuids = uuids

    def generate_plugins(self):
        all_plugins = []
        if self.env != "local":
            plugin_data = self.plugins_data.get('routes', {})
            for route_name, route_info in plugin_data.items():
                for key in route_info:
                    plugin = Plugin(route_name, route_info[key], self.uuids)
                    plugin_config = plugin._generate_plugin_config()
                    if plugin_config is not None:
                        all_plugins.append(plugin_config)
        prometheus_plugin = {
            'name': 'prometheus',
            'config': {
                'per_consumer': False,
                'status_code_metrics': True,
                'latency_metrics': True
            }
        }
        all_plugins.append(prometheus_plugin)
        structured_services = {"plugins": all_plugins}
        return yaml.dump(structured_services, default_flow_style=False)


class Plugin:
    def __init__(self, name, info, uuids):
        self.name = name
        self.info = info
        self.uuids = uuids
        self.response_cache = self.info.get('response_cache')

    def _generate_plugin_config(self):
        if self.info.get('response-caching') == True or self.info.get('response-caching') == 'long':
            return self._generate_request_transformer(self.info)

    def _generate_request_transformer(self, data):
        upstream_url = 'upstream-url:' + self._get_upstream_url()
        return {
            'consumer': 'anonymous-access',
            'enabled': True,
            'name': 'request-transformer',
            'config': {
                'append': {
                    'headers': [upstream_url]
                },
                'remove': {
                    'headers': ['Authorization', 'upstream-url']
                }
            },
            'protocols': ['grpc', 'grpcs', 'http', 'https'],
            'route': self.uuids.get(f'{self.name}_{data["type"]}')
        }

    def _get_upstream_url(self):
        if self.name == 'github':
            return 'https://api.github.com'
        elif self.name == 'grep':
            return 'https://data.udir.no'
        return f'http://{self.name}.default.svc.cluster.local'

    def _get_route(self, data):
        if self.name == 'github':
            return ['github']
        elif self.name == 'grep':
            return ['grep']
        return data.get('paths')

    def _response_cache_name(self):
        if self.response_cache and self.response_cache == 'long':
            return 'response_caching_long'
        elif self.response_cache:
            return 'response_caching'
        else:
            return None
