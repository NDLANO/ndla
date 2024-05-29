from ....ndla_settings import kong_config_file
from dacite import from_dict
from ..api_gateway_config_models import KongConfig
from dataclasses import asdict


def test_loading_api_gatway_configuration():
    from ruamel.yaml import YAML

    yaml = YAML(typ="safe")
    with open(kong_config_file, "r") as fo:
        kong_config = yaml.load(fo)
        x = from_dict(KongConfig, kong_config)
        d = asdict(x)

        # TODO: Make this happen
        assert d == kong_config
