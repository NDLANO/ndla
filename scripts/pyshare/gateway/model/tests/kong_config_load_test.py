def test_loading_api_gatway_configuration() -> None:
    from ..api_gateway_config_models import kongconfig_from_dict
    import pathlib
    import os
    from ruamel.yaml import YAML

    test_dir = pathlib.Path(__file__).parent.resolve()
    kong_config_location = os.path.join(
        test_dir, "../../../../../config/api-gateway-config.yml"
    )

    yaml = YAML(typ="safe")
    with open(kong_config_location, "r") as file:
        kong_config = yaml.load(file)
        loaded = kongconfig_from_dict(kong_config)

    assert loaded is not None
