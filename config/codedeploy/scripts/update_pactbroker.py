#!/usr/bin/env python
import subprocess
import shlex
import json
import os
import requests

SESSION = requests.Session()


def get_pact_broker_info(env):
    command = "aws s3 cp s3://{env}.secrets.ndla/pact-broker.secrets -".format(env=env.get("NDLA_ENVIRONMENT"))
    response = subprocess.check_output(shlex.split(command))
    return json.loads(response)


def get_tags(env):
    version_url = "{pact_broker_url}/pacticipants/{component}/versions" \
        .format(pact_broker_url=env.get('PACT_BROKER_URL'),
                component=env.get("COMPONENT_NAME"))

    res = SESSION.get(version_url,
                      auth=(env.get("PACT_BROKER_USERNAME"),
                            env.get("PACT_BROKER_PASSWORD")))

    print("Got status code '{}' from pact-broker".format(res.status_code))

    to_delete = []

    if res.status_code == 200:
        versions = res.json().get('_embedded', {}).get('versions', [])
        for ver in versions:
            version_tags = ver.get('_embedded', {}).get('tags', [])
            for tag in filter(lambda x: x.get('name') == env.get("NDLA_ENVIRONMENT"), version_tags):
                to_delete.append(tag.get('_links', {}).get('self', {}).get('href'))

    return to_delete


with open('/tmp/deploy_environment.env', 'r') as ef:
    deployment_vars = {name: val for name, val in (v.split('=') for v in ef.read().splitlines())}
    environment = os.environ.copy()
    environment.update(deployment_vars)
    environment.update(get_pact_broker_info(environment))

tag_to_delete_urls = get_tags(environment)

for url in tag_to_delete_urls:
    dres = SESSION.delete(url, auth=(environment.get("PACT_BROKER_USERNAME"), environment.get("PACT_BROKER_PASSWORD")))
    print("Got status code '{}' from pact-broker when DELETEing '{}'".format(dres.status_code,
                                                                             url))

pres = SESSION.put(
    "{url}/pacticipants/{comp}/versions/{ver_tag}/tags/{env}".format(url=environment.get("PACT_BROKER_URL"),
                                                                     comp=environment.get("COMPONENT_NAME"),
                                                                     ver_tag=environment.get("TAG"),
                                                                     env=environment.get("NDLA_ENVIRONMENT")),
    auth=(environment.get("PACT_BROKER_USERNAME"), environment.get("PACT_BROKER_PASSWORD")),
    headers={"Content-Type": "application/json"})

print("Got status code '{}' from pact-broker when setting tag '{}' for {}:{}".format(pres.status_code,
                                                                                     environment.get(
                                                                                         "NDLA_ENVIRONMENT"),
                                                                                     environment.get("COMPONENT_NAME"),
                                                                                     environment.get("TAG")))
