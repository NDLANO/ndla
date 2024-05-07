import ruamel.yaml as yaml

from .. import ndla_settings as settings


class CustomDumper(yaml.Dumper):
    def ignore_aliases(self, data):
        return True


class ServiceManager:
    def __init__(self, env, uuids, data):
        self.env = env
        self.uuids = uuids
        self.services_data = data

    def _flatten_list_of_lists(self, list_of_lists):
        return [item for sublist in list_of_lists for item in sublist]

    def generate_services(self):
        all_services, cache_services, cache_long = [], [], []
        service_data = self.services_data.get('services', {})
        route_data = self.services_data.get('routes', {})

        response_cache_structure = None
        response_cache_long_structure = None

        for service_name, service_info in service_data.items():
            if service_name == 'response_caching':
                response_cache_structure = Service(
                    service_name, service_info, route_data, self.env, self.uuids)._build_response_cache(8080)
                cache_services.insert(0, response_cache_structure)
            elif service_name == 'response_caching_long':
                response_cache_long_structure = Service(
                    service_name, service_info, route_data, self.env, self.uuids)._build_response_cache(8081)
                cache_long.insert(0, response_cache_long_structure)
            else:
                service = Service(service_name, service_info,
                                  route_data, self.env, self.uuids)
                service_config, response_cache, response_long = service._generate_service_config()
                if service_config:
                    all_services.extend(service_config)
                if response_cache:
                    cache_services.append(response_cache)
                if response_long:
                    cache_long.append(response_long)

        if cache_services:
            routes = cache_services[1:]
            response_cache_structure['routes'] = self._flatten_list_of_lists(
                routes)
        if cache_long:
            routes = cache_long[1:]
            response_cache_long_structure['routes'] = self._flatten_list_of_lists(
                routes)

        all_services.extend(
            [response_cache_structure, response_cache_long_structure])

        structured_services = {"services": all_services}

        return yaml.dump(structured_services, default_flow_style=False, Dumper=CustomDumper)


class Service:
    def __init__(self, name, info, route, env, uuids):
        self.name = name
        self.info = info
        self.route = route.get(name)
        self.env = env
        self.uuids = uuids

    def _build_response_cache(self, port, routes=None):
        response_cache_structure = {
            'name': self.name,
            'enabled': True,
            'connect_timeout': 300000,
            'read_timeout': 300000,
            'write_timeout': 300000,
            'retries': 5,
            'protocol': 'http',
            'host': 'localhost',
            'port': port,
        }
        if routes is not None:
            response_cache_structure['routes'] = routes
        return response_cache_structure

    def _create_upstream_host(self, set_upstream=False):
        host = self.info.get("upstream-host", {})
        upstream_is_string = isinstance(host, str)

        protocol = "https://"

        if self.env not in host or self.name == "groups":
            protocol = "http://"

        if not upstream_is_string:
            apex_domain = settings.kubernetes_domain if self.env != settings.local_environment else "ndla-local"
            hostname = self.info.get('hostname', self.name)
            host = host.get(self.env, "{}.{}".format(hostname, apex_domain))

        upstream_path = self.route.get('open', {}).get('upstream-path', '')

        if set_upstream:
            host = protocol + host + upstream_path
        return host

    def _create_service_config(self, route, only_route=False, cache=False):
        if only_route:
            return self._setup_routes(self.name, route, cache)
        else:
            upstream_host = self._create_upstream_host()
            service_config = {
                'name': self.name,
                'enabled': True,
                'connect_timeout': 300000,
                'read_timeout': 300000,
                'write_timeout': 300000,
                'retries': 5,
                'protocol': self.info.get('scheme', 'http'),
                'host': upstream_host,
                'port': self.info.get('port', 80),
            }
            if 'path' in self.info:
                service_config['path'] = self.info.get('path')
            if route.get('response-caching') == False or self.env == settings.local_environment:
                service_config['routes'] = [
                    self._setup_routes(self.name, route, cache)]
            return service_config

    def _set_request_transformer(self):
        return {
            'config': {
                'append': {
                    'headers': [
                        f'upstream-url: {self._create_upstream_host(True)}'
                    ]
                },
                'remove': {
                    'headers': [
                        'upstream-url'
                    ]
                },
            },
            'enabled': True,
            'name': 'request-transformer',
            'protocols': [
                'grpc',
                'grpcs',
                'http',
                'https'
            ]
        }

    def _set_correlation_id(self):
        return {
            'config': {
                'echo_downstream': False,
                'generator': 'uuid',
                'header_name': 'X-Correlation-ID'
            },
            'enabled': True,
            'name': 'correlation-id',
            'protocols': [
                'grpc',
                'grpcs',
                'http',
                'https'
            ]
        }

    def _set_cors(self):
        return {
            'config': {
                'credentials': True,
                'exposed_headers': ['*'],
                'headers': [
                    'DNT',
                    'X-CustomHeader',
                    'Keep-Alive',
                    'User-Agent',
                    'X-Requested-With',
                    'If-Modified-Since',
                    'Cache-Control',
                    'Content-Type',
                    'Authorization',
                    'FeideAuthorization',
                    'VersionHash'
                ],
                'max_age': None,
                'methods': [
                    'GET',
                    'POST',
                    'PUT',
                    'PATCH',
                    'DELETE',
                    'HEAD'
                ],
                'origins': ['*'],
                'preflight_continue': False
            },
            'enabled': True,
            'name': 'cors',
            'protocols': [
                'grpc',
                'grpcs',
                'http',
                'https'
            ]
        }

    def _set_jwt(self):
        return {
            'config': {
                'anonymous': 'anonymous-access',
                'claims_to_verify': ['exp'],
                'cookie_names': [],
                'header_names': ['authorization'],
                'key_claim_name': settings.auth0_jwt_key_claim_name,
                'maximum_expiration': 0,
                'run_on_preflight': True,
                'secret_is_base64': False,
                'uri_param_names': ['jwt']
            },
            'enabled': True,
            'name': 'jwt',
            'protocols': [
                'grpc',
                'grpcs',
                'http',
                'https'
            ]
        }

    def _set_up_hosts(self):
        if self.env == 'local':
            return settings.local_allowed_hosts
        elif self.env == 'test':
            return settings.ndla_allowed_hosts

    def _setup_routes(self, service_name, route, cache):
        plugins = [
            self._set_correlation_id(),
            self._set_cors(),
        ]
        if cache:
            plugins.append(self._set_request_transformer())
        if route.get('type') == 'secured':
            plugins.append(self._set_jwt())
        route_config = {
            'hosts': self._set_up_hosts(),
            'https_redirect_status_code': 426,
            'id': self.uuids.get(f'{service_name}_{route["type"]}'),
            'path_handling': 'v0',
            'paths': route.get('paths'),
            'plugins': plugins,
            'preserve_host': route.get('preserve_host', False),
            'protocols': [
                'http'
            ],
            'regex_priority': 0,
            'request_buffering': True,
            'response_buffering': True,
            'strip_path': route.get('strip-path', False),
        }
        return route_config

    def _generate_service_config(self):
        service, response_cache, response_long = [], [], []
        if self.route is None:
            return [self._create_service_config(self.route)], response_cache, response_long

        append_to_service = False

        should_skip = (
            not self.route.get('secured', {}).get('response-caching', True) and
            not self.route.get('open', {}).get('response-caching', True) or
            self.env == settings.local_environment
        )

        if should_skip:
            service = self._configure_non_cached_routes(service)
        else:
            for _, route_value in self.route.items():
                caching_type = route_value.get('response-caching')
                if caching_type:
                    response_cache.append(self._create_service_config(
                        route_value, only_route=True, cache=True))
                    if append_to_service or len(self.route.items()) == 1:
                        service.append(
                            self._create_service_config(route_value))
                    append_to_service = True
                elif caching_type == 'long':
                    response_long.append(self._create_service_config(
                        route_value, only_route=True, cache=True))
                    if append_to_service or len(self.route.items()) == 1:
                        service.append(
                            self._create_service_config(route_value))
                    append_to_service = True
                else:
                    service.append(self._create_service_config(route_value))
        return service, response_cache, response_long

    def _configure_non_cached_routes(self, service):
        secured_config, open_config = None, None
        if 'secured' in self.route:
            secured_config = self._create_service_config(
                self.route.get('secured'))
        if 'open' in self.route:
            if secured_config == None:
                open_config = self._create_service_config(
                    self.route.get('open'))
            else:
                open_config = self._create_service_config(
                    self.route.get('open'), True)
        if secured_config and open_config and 'routes' in secured_config:
            self._merge_route_configs(secured_config, open_config)
        if secured_config:
            service.append(secured_config)
        elif open_config:
            service.append(open_config)
        return service

    def _merge_route_configs(self, secured_config, open_config):
        secured_config['routes'].append({
            'hosts': open_config.get('hosts', []),
            'https_redirect_status_code': open_config.get('https_redirect_status_code', 426),
            'id': open_config.get('id', 'default-id'),
            'path_handling': open_config.get('path_handling', 'v0'),
            'paths': open_config.get('paths', []),
            'plugins': open_config.get('plugins', []),
            'preserve_host': open_config.get('preserve_host', False),
            'protocols': open_config.get('protocols', ['http']),
            'regex_priority': open_config.get('regex_priority', 0),
            'request_buffering': open_config.get('request_buffering', True),
            'response_buffering': open_config.get('response_buffering', True),
            'strip_path': open_config.get('strip_path', False)
        })
