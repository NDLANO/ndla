#!/usr/bin/env pytho
n
# coding:utf-8

import requests
from termcolor import cprint

from . import ndla_settings as settings
from .ndla_utils import milestone_message, error_message

_username, _password = settings.grafana_username, settings.grafana_password


def _api_get(resource):
    return requests.get("https://{}/{}".format(settings.grafana_host, resource), auth=(_username, _password))


def _api_post(resource, data):
    return requests.post("https://{}/{}".format(settings.grafana_host, resource), auth=(_username, _password), json=data)


def _get_grafana_data_sources():
    response = _api_get("/api/datasources")
    if response.status_code == 200:
        return response.json()
    error_message(
        "Failed to retrieve grafana data sources. The status code is {}, message {}".format(response.status_code,
                                                                                            response.text))
    return None


def _build_data_source_for(env_name):
    jsonData = {"defaultRegion": "eu-central-1"}
    if env_name is not "test":
        jsonData["assumeRoleArn"] = "arn:aws:iam::{}:role/cloudwatchAccess".format(settings.aws_accounts.get(env_name))

    return {
        "name": env_name,
        "type": "cloudwatch",
        "access": "proxy",
        "jsonData": jsonData,
    }


def add_data_source(env_name):
    cprint("\nUpdating monitoring sources", attrs=['bold'])
    valid_accounts = ["test"] + list(settings.aws_accounts.keys())
    if env_name not in valid_accounts:
        milestone_message(
            "Environment {} is not a separate account (these are: {}). Data source will not be added".format(env_name,
                                                                                                  valid_accounts))
        return

    existing_data_sources = _get_grafana_data_sources()
    if existing_data_sources is None:
        return

    existing_data_source_names = [data_source["name"] for data_source in existing_data_sources]
    if env_name in existing_data_source_names:
        milestone_message("{} is already a registered data source".format(env_name))
        return

    response = _api_post("/api/datasources", _build_data_source_for(env_name))
    if not response.status_code == 200:
        error_message("Failed to add data source for {}".format(env_name))
        return

    milestone_message("Successfully added grafana data source for {}".format(env_name))
