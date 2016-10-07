from pyshare import ndla_utils


def test_get_available_environments():
    assert ndla_utils.get_available_environments() == "local prod staging test"


def test_get_components_for_environment():
    component_list = ['ndla/api-documentation', 'ndla/api-gateway', 'ndla/auth', 'ndla/content-api', 'ndla/h5p-api',
                      'ndla/image-api', 'ndla/learningpath-api', 'ndla/learningpath-frontend', 'ndla/mapping-api',
                      'ndla/ndla-styleguide', 'ndla/oembed-proxy', 'ndla/proxy', 'ndla/search-engine',
                      'ndla/test-clients', 'ndla/udir-proxy']
    assert ndla_utils.get_components_for_environment('test') == component_list
