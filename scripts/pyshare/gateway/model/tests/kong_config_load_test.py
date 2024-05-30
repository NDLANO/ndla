def test_loading_api_gatway_configuration():
    from ..api_gateway_config_models import kong_config_from_config_file

    loaded = kong_config_from_config_file()
    assert loaded is not None
