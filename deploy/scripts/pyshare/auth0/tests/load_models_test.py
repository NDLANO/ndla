def test_loading_auth0_configuration() -> None:
    from ..models import auth0_config_from_dict
    import pathlib
    import os
    from ruamel.yaml import YAML

    test_dir = pathlib.Path(__file__).parent.resolve()
    config_location = os.path.join(test_dir, "../../../../config/auth0-config.yml")

    yaml = YAML(typ="safe")
    with open(config_location, "r") as file:
        yaml_dict = yaml.load(file)
        loaded = auth0_config_from_dict(yaml_dict)

    assert loaded is not None
