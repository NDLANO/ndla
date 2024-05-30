def test_loading_api_gatway_configuration():
    from ....ndla_settings import kong_config_file
    from ..api_gateway_config_models import KongConfig
    from dataclasses import asdict
    from ruamel.yaml import YAML

    yaml = YAML(typ="safe")
    with open(kong_config_file, "r") as fo:
        kong_config = yaml.load(fo)
        x = KongConfig.from_dict(kong_config)
        d = asdict(x)
