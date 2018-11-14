#!/usr/bin/env python

import queue as Queue
from fabric import Connection
import os
import requests
import sys
import tabulate
from termcolor import colored
from threading import Thread
from . import ndla_settings as settings
from . import ssh_utils
from .ndla_utils import warning_message
from .s3 import S3

__USER = "ndla"
__SCRIPT_FILE = "jumpserver_docker_version.py"
__GITHUB_OWNER = "NDLANO"
__GITHUB_TOKEN_NAME = "GITHUB_NDLANO_TOKEN"
__GITHUB_TOKEN = "" if __GITHUB_TOKEN_NAME not in os.environ else os.environ[__GITHUB_TOKEN_NAME]


def __construct_output_string_list(container_info_string, server_dict):
    container_string_list = []

    # Split up and clean up the information string,
    # and save them so the IPs can be used as a lookup key.
    container_info_dict = {
        x[0]: x[1].split(':')[1]  # Use only sha-1
        for x in
        [list(map(str.strip, x.split('\t'))) for x in filter(None, container_info_string.split('\n'))]
    }

    # Loop through all servers, instead of the result IPs, in case one or more containers didn't respond.
    for ip in list(server_dict.keys()):
        if ip in container_info_dict:
            version = container_info_dict[ip]
        else:
            version = "[NOT FOUND]"

        name = server_dict[ip]["name"]
        i_id = server_dict[ip]["instance_id"]
        container_string_list.append([name, i_id, ip, version])

    return sorted(container_string_list, key=(lambda x: x[0]))


def __format_output_string(container_string_list, extra_headers):
    rows = [[num] + vals for num, vals in enumerate(container_string_list)]
    headers = ["#", "NAME", "INSTANCE_ID", "IP", "IMAGE_VERSION"] + extra_headers

    return tabulate.tabulate(rows, headers, tablefmt="plain")


# Do a lookup to the GitHub API and retrieve a JSON object with commit information.
# Return (put in queue) the commit message and date.
#
# NOTE: The GitHub API only allows ~60 calls within a certain timeframe (an hour?),
#       which will be reached with 2 function calls.
#       By creating a Personal Access Token, and adding this to an environment variable
#       (specified at the top of this file as '__GITHUB_TOKEN_NAME'),
#       this limit is raised to 5000 API calls per hour.
def __get_commit_message(i, long_name, sha, queue):
    repo = long_name.split('.')[1]
    base_url = "https://api.github.com/repos/{owner}/{repo}/commits/{sha1}"
    headers = {"Authorization": "token %s" % __GITHUB_TOKEN}
    request = requests.get(base_url.format(owner=__GITHUB_OWNER, repo=repo, sha1=sha), headers=headers)

    api_limit = "API rate limit exceeded"
    commit_error = "<<COMMIT NOT ON MASTER>>"

    rjson = request.json()

    if "commit" in rjson:
        commit = rjson["commit"]
        message = commit["message"].split('\n')[0]
        date = commit["committer"]["date"].split('T')[0]

    elif "message" in rjson and str(rjson["message"]).startswith(api_limit):
        message = colored(api_limit, color="red")
        date = '-'*10

    else:
        message = colored(commit_error, color="yellow")
        date = '-'*10

    queue.put((i, message, date))
    queue.task_done()


def __append_all_commit_messages(string_list):
    threads = []
    queue = Queue.Queue()

    for i, (name, i_id, ip, version) in enumerate(string_list):
        t = Thread(target=__get_commit_message, args=(i, name, version, queue))
        threads.append(t)
        t.start()

    for t in threads:
        t.join()

    for i, message, date in list(queue.queue):
        string_list[i] += [message, date]


# Based on the '_list_releases' function in 'release.py'
def __get_release_date(i, component, env_name, sha, queue):
    objects = S3(settings.s3_bucket_codedeploy_name, env_name=env_name).list_objects(component)
    release_name = "{}/{}.zip".format(component, sha)
    object = S3(settings.s3_bucket_codedeploy_name, env_name=env_name).get_object_meta(release_name)
    latest = objects[0]

    is_latest = release_name == latest["Key"]
    release_date = object["LastModified"].date().isoformat()
    if is_latest:
        release_date = colored(release_date, color="green")

    branch_name = object.get("Metadata", {}).get("branch", "")
    queue.put((i, branch_name, release_date))
    queue.task_done()


def __append_all_release_dates(string_list, env_name):
    threads = []
    queue = Queue.Queue()

    for i, (name, i_id, ip, version) in enumerate(string_list):
        t = Thread(target=__get_release_date, args=(i, name, env_name, version, queue))
        threads.append(t)
        t.start()

    for t in threads:
        t.join()

    for i, branch_name, release_date in list(queue.queue):
        string_list[i] += [release_date, branch_name]


def get_container_versions(env_name, with_commit_message, release_date, components):
    servers = ssh_utils.get_servers_uncached(env_name)
    jumpserver = ssh_utils.find_jumpserver(servers)

    if components and not "all" in components:
        servers = [x for x in servers if x["name"] in components]

    server_dict = {x["private_ip"]: x for x in servers}
    ip_args = ' '.join(list(server_dict.keys()))

    jumpserver_script_location = "/home/{}/{}".format(__USER, __SCRIPT_FILE)
    host_string = "{}@{}".format(__USER, jumpserver["public_ip"])

    # Connect to the jumpserver, and call the script with all current private IPs as arguments.
    # The result is a string containing the container version for all IPs.
    # This assumes only one container per server.
    with Connection(host_string) as c:
        container_info_string = c.run("python {} {}".format(jumpserver_script_location, ip_args), hide=True).stdout

    output_string_list = __construct_output_string_list(container_info_string, server_dict)
    extra_headers = []

    if release_date:
        __append_all_release_dates(output_string_list, env_name)
        extra_headers = ["RELEASE_DATE (green = latest)", "Branch"]

    elif with_commit_message and __GITHUB_TOKEN == "":
        warning_message("Flag ignored. The environment variable {} must be set.".format(__GITHUB_TOKEN_NAME))
        warning_message("To be able to use this flag, a Personal Access Token must be created on GitHub.")
        warning_message("Copy this token, and save it as {} in your .bash_profile (or similar file).".format(__GITHUB_TOKEN_NAME))
        warning_message("This is to increase the limit of API calls that can be made.")

    elif with_commit_message:
        __append_all_commit_messages(output_string_list)
        extra_headers = ["COMMIT_MESSAGE", "COMMIT_DATE"]

    formatted_output_string = __format_output_string(output_string_list, extra_headers)
    print(formatted_output_string)


if __name__ == '__main__':
    sys.exit(get_container_versions(sys.argv[1:]))
