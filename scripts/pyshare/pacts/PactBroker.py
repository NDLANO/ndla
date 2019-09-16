from .. import ndla_settings as settings
from ..ndla_utils import warning_message, milestone_message, error_message
import requests


class PactBroker:
    def __init__(self, verbose=False):
        self.session = requests.Session()
        self.verbose = verbose

    def update_environment_tag(self, component_info):
        milestone_message("Updating pact-broker environment tag")
        self.__delete_environment_tags(component_info)
        self.__add_tag_to_version(component_info)

    def __get_delete_urls_for_component_env_tags(self, component_info):
        """Gets all urls from pact broker to call to delete tags of current environment for specified component"""
        version_url = "{pact_broker_url}/pacticipants/{component}/versions" \
            .format(pact_broker_url=settings.pact_broker_url,
                    component=component_info.component_name)

        res = self.session.get(version_url,
                               auth=(
                                   settings.pact_broker_username,
                                   settings.pact_broker_password
                               ))

        environment_tags = []

        if res.status_code in range(200, 300):
            versions = res.json().get('_embedded', {}).get('versions', [])
            for ver in versions:
                version_tags = ver.get('_embedded', {}).get('tags', [])
                for tag in filter(lambda x: x.get('name') == component_info.environment, version_tags):
                    environment_tags.append(tag.get('_links', {}).get('self', {}).get('href'))
        else:
            error_message(f"Fetching delete urls from pact-broker resulted in status code: '{res.status_code}'")
            return []

        return environment_tags

    def __delete_environment_tags(self, component_info):
        delete_tag_urls = self.__get_delete_urls_for_component_env_tags(component_info)

        for url in delete_tag_urls:
            delete_res = self.session.delete(url,
                                             auth=(
                                                 settings.pact_broker_writeusername,
                                                 settings.pact_broker_writepassword
                                             ))
            if delete_res.status_code in range(200, 300) and self.verbose:
                milestone_message(f"Successfully deleted '{url}'...")
            elif delete_res.status_code not in range(200, 300):
                warning_message(f"Something wrong when deleting '{url}', got status code: '{delete_res.status_code}'.")

    def __add_tag_to_version(self, component_info):
        put_tag_url = "{url}/pacticipants/{comp}/versions/{ver_tag}/tags/{env}".format(
            url=settings.pact_broker_url,
            comp=component_info.component_name,
            ver_tag=component_info.tag,
            env=component_info.environment
        )
        put_tag_res = self.session.put(put_tag_url,
                                       auth=(
                                           settings.pact_broker_writeusername,
                                           settings.pact_broker_writepassword
                                       ),
                                       headers={"Content-Type": "application/json"})

        if put_tag_res.status_code in range(200, 300) and self.verbose:
            milestone_message(
                f"Successfully PUT {component_info.environment} to {component_info.component_name}:{component_info.tag}...")
        elif put_tag_res.status_code not in range(200, 300):
            warning_message(
                f"Something wrong when PUT'ing {component_info.environment} to {component_info.component_name}:{component_info.tag}...")
