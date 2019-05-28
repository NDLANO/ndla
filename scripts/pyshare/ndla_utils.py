# -*- coding: UTF-8 -*-


import csv
import os
import random
import string

import datetime
import sys
import shlex
import yaml
import json
import tempfile
import traceback
from git import Repo
from termcolor import colored
from time import time
from shutil import make_archive, copytree, copy, rmtree, which
from subprocess import call, Popen, PIPE, STDOUT
from fabric.connection import Connection
import difflib

from .ndla_settings import runtime_env, logger
from . import ndla_settings as settings

def get_local_bind_port(component):
    with open(settings.local_docker_config_file, 'r') as stream:
        yamlcontent = yaml.load(stream)
        return yamlcontent["services"][component.component_name]["ports"][0].split(":")[0]


def autocomplete(args, available_values):
    if len(args) > len(available_values):
        return []
    else:
        return available_values[len(args)]


def check_deploy_branch():
    if runtime_env == "local":
        deploy_repo_path = "{}/deploy".format(os.environ["NDLA_HOME"])
        repo = Repo(path=deploy_repo_path)
        git = repo.git

        git.remote("update")
        branches = git.branch().split('\n')
        current_branch = [x for x in branches if '*' in x][0].strip('*').strip()
        commits_behind = int(git.rev_list("--left-right", "--count", "origin/master...@").split('\t')[0])

        if commits_behind > 0:
            output = ' '.join([
                colored("WARNING: Your current", 'yellow'),
                colored("deploy", 'yellow', attrs=["bold"]),
                colored("branch '{}' is".format(current_branch), 'yellow'),
                colored("{}".format(commits_behind), 'yellow', attrs=["bold"]),
                colored("commits behind 'master'.", 'yellow')
            ])
            print(output)

            if not confirm("Do you want to continue?", default=False):
                sys.exit(1)


def env_folders():
    return [name for name in os.listdir(settings.environments_path) if not name == 'config' and
            os.path.isdir(os.path.join(settings.environments_path, name))]


def environment_state_path(environment):
    return os.path.join(settings.environments_path, environment)


def get_all_local_components():
    components_config = yaml.load(open(settings.local_docker_config_file, "r"))
    return list(components_config["services"].keys())


def get_all_aws_components():
    return [name.partition(".")[0] for name in os.listdir(settings.remote_docker_config_folder) if
            not name in ['standard-component.yml', 'migration-api.yml']]


def get_component_in_current_dir():
    curdir = os.getcwd()
    containingdir = os.path.dirname(curdir)
    return os.path.relpath(curdir, containingdir)


def generate_batch_zip(paths_file, zip_target):
    release_dir = tempfile.mkdtemp()
    with cd(release_dir):
        call(shlex.split("mkdir pyshare"))
    script_dir = release_dir + "/pyshare/"
    with open(paths_file, "r") as paths:
        for line in paths:
            line = line.replace("\r", "").replace("\n", "")
            if line.startswith("#"):  # comment. Ignore
                continue
            if line.endswith("/"):
                src = os.path.join(settings.ndla_deploy_path, "scripts", line)
                dest = os.path.join(script_dir, os.path.basename(line[:-1]))
                copytree(src, dest)
            else:
                src = os.path.join(settings.ndla_deploy_path, "scripts", line)
                copy(src, script_dir)

    zip_location = make_archive("{}".format(release_dir), "zip", release_dir)
    copy(zip_location, zip_target)
    rmtree(release_dir)


def run_local(command, env_vars=None, print_stderr=False):
    if not env_vars:
        env_vars = {}
    stderr_pipe = STDOUT if print_stderr else PIPE
    proc = Popen(shlex.split(command), stdout=PIPE, stderr=stderr_pipe, env={**os.environ, **env_vars})

    output = proc.stdout.read().decode("utf-8")
    print(output)
    return output

# host_string with format user@host:port
def run_remote(command, host_string):
    with Connection(host_string) as c:
        return c.run(command).stdout


def password_with_length(length):
    return ''.join(random.choice(string.ascii_letters + string.digits) for _ in list(range(length)))

def random_string(length):
    return password_with_length(length)

def fail_with_message(message):
    print(colored(">>> {}".format(message), "red"))
    exit(1)


def error_message(message):
    if logger is not None:
        logger.error(message)
    else:
        print(colored(">>> {}".format(message), "red"))


def milestone_message(message):
    if logger is not None:
        logger.info(message)
    else:
        print(colored(">>> {}".format(message), "green"))


def warning_message(message):
    if logger is not None:
        logger.warn(message)
    else:
        print(colored(">>> {}".format(message), "yellow"))


def info_message(message, bold=False):
    if logger is not None:
        logger.info(message)
    else:
        attrs = ["bold"] if bold else []
        print(colored(">>> {}".format(message), "white", None, attrs))


def print_json(message, verbose):
    if verbose:
        print (json.dumps(message, indent=2, separators=(',', ': ')))
    else:
        print (json.dumps(message))


class cd:
    def __init__(self, path, verbose=False, create_if_not_exists=False):
        self.verbose = verbose
        self.create_if_not_exists = create_if_not_exists
        self.path = os.path.expanduser(path)

    def __exit__(self, exc_type, exc_val, exc_tb):
        if exc_type and exc_val and exc_tb:
            traceback.print_tb(exc_tb)
            print(exc_val)

        if self.verbose:
            info_message("Leaving directory {}".format(self.path))
        os.chdir(self.old_path)

    def __create_if_not_exists(self):
        if not os.path.exists(self.path):
            os.makedirs(self.path)

    def __enter__(self):
        if self.verbose:
            info_message("Entering directory {}".format(self.path))
        if self.create_if_not_exists:
            self.__create_if_not_exists()

        self.old_path = os.getcwd()
        os.chdir(self.path)
        return self


class ProgressReport:
    def __init__(self, print_progress_for_every_n_item=10):
        self.__items_processed = 0

        self.__print_progress_for_every_n_item = print_progress_for_every_n_item
        self.__last_status_print = 0

    def __finished(self):
        return self.__items_processed >= self.__total_num_items

    def __update_progress(self, items_processed):
        self.__items_processed += items_processed

        self.__last_status_print += items_processed
        if self.__last_status_print >= self.__print_progress_for_every_n_item or self.__finished():
            self.__last_status_print = 0
            milestone_message(self)

    def __processed_one(self):
        self.__update_progress(1)

    def __call__(self, items):
        self.__total_num_items = len(items)

        self.__start = time()
        for item in items:
            yield item
            self.__processed_one()

    def __str__(self):
        duration = time() - self.__start
        tempo = self.__items_processed / duration
        estimate = datetime.datetime.now() + datetime.timedelta(seconds=((self.__total_num_items - self.__items_processed) / tempo))

        if self.__finished():
            return "Imported {} items in {:.1f} seconds. Finished on {}".format(self.__total_num_items, duration, datetime.datetime.now())

        return "Imported {}/{} items in {:.1f} seconds. {:.2f} items per second. Estimated end time is {}".format(self.__items_processed,
                                                                                                                  self.__total_num_items,
                                                                                                                  duration,
                                                                                                                  tempo,
                                                                                                                  estimate)


# Make the user select a number in the range start-end.
# If the user passes an empty line, default is returned
def get_selection(message, start, end, default=0):
    print("{} ({}-{})[{}]:".format(message, start, end, default), end=' ')
    selection = input()
    selection = default if len(selection) == 0 else int(selection)

    if selection > end or selection < start:
        print("Enter a number between %d and %d" % (start, end))
        sys.exit(1)

    return selection


def __row_to_dict(row, headers):
    header_indexes = {}
    for idx, h in enumerate(headers):
        if not h in header_indexes:
            header_indexes[h] = [idx]
        else:
            header_indexes[h] += [idx]

    result = {}
    for header in list(header_indexes.keys()):
        if len(header_indexes[header]) > 1:
            result[header] = [row[idx] for idx in header_indexes[header]]
        else:
            result[header] = row[header_indexes[header][0]]

    return result


# read csv file and create a list of dictionaries.
# f.ex, the csv file:
# title,description,type,label,type,label
# hammer,bang,tool,hammer,subject,build
# flower,sunny,weather,nice,subject,build
#
# will be transformed into:
# [{"title": "hammer", "description": "bang", "type": ["tool", "subject"], "label": ["hammer", "build"]},
#  {"title": "flower", "description": "sunny", "type": ["weather", "subject"], "label": ["nice", "build"]}]
def read_csv_file(filename):
    with open(filename) as f:
        reader = csv.reader(f)
        rows = [[x.strip() for x in row] for row in reader]
        headers = rows.pop(0)

        return [__row_to_dict(row, headers) for row in rows]


def get_ndla_source_host(env):
    return "red.ndla.no" # all environments uses red as source


# prints a bullet list to stream from a list.
# The list can contain other lists. These will be printed as nested bullet lists
#
# f.ex print_bullet_list(["hi", ["hello", "bye", ["still there?"]], "hello?"]) will print
# * hi
#     * hello
#     * bye
#         * still there?
# * hello?
def print_bullet_list(lst, stream=sys.stdout, bullet_string="* ", depth=0):
    for ent in lst:
        if isinstance(ent, list):
            print_bullet_list(ent, stream=stream, bullet_string=bullet_string, depth=depth + 1)
            continue

        bullet_point = "{indent}{bullet}{data}".format(indent=" " * (depth * 4), bullet=bullet_string, data=ent)
        print(bullet_point, file=stream)

def confirm(msg, default=False):
    default_str = "Y/n" if default else "y/N"
    res = input("{msg} [{default}]: ".format(msg=msg, default=default_str)).lower()
    return res == "yes" or res == "y" or res == "" and default

def verify_env_variables_are_set(env):
    """Validates that necessary environment variables are set"""
    def old__make_sure_env_variables_are_set():
        for variable in ['AWS_ACCESS_KEY_ID', 'AWS_SECRET_ACCESS_KEY', 'NDLA_DEPLOY']:
            if variable not in os.environ:
                raise EnvironmentError('You have to set the environment variable: {}'.format(variable))

    def new__make_sure_env_variables_are_set():
        missing = {'AWS_ACCESS_KEY_ID', 'AWS_SECRET_ACCESS_KEY', 'NDLA_DEPLOY'} - set(os.environ)
        if missing:
            error_message(f"Environment variable(s) missing: {', '.join(missing)}")
        return len(missing) > 0

    if settings.env_is_k8s_enabled(env):
        return new__make_sure_env_variables_are_set()
    else:
        return old__make_sure_env_variables_are_set()


def environment_is_correctly_set_up(env):
    is_missing_env_vars = verify_env_variables_are_set(env)

    required_programs = ["kubectl", "aws-iam-authenticator", "helm", "terraform", "linkerd"]
    missing_programs = [program for program in required_programs if which(program) is None]

    is_missing_programs = len(missing_programs) > 0
    if is_missing_programs:
        error_message(f"Missing program(s) need to be installed: {', '.join(missing_programs)}")

    is_missing_helm_plugins = True
    if "helm" not in missing_programs:
        p = Popen(shlex.split("helm plugin list"), stdout=PIPE)
        if p.wait() != 0:
            error_message("Failed to fetch installed helm plugins!")
            return False

        plugins = {row.decode("utf-8").split("\t")[0] for row in p.stdout.read().splitlines()[1:]}
        required_helm_plugins = {"push"}
        missing_helm_plugins = required_helm_plugins - plugins

        is_missing_helm_plugins = len(missing_helm_plugins) > 0
        if is_missing_helm_plugins:
            error_message(f"Missing helm plugins: {', '.join(missing_helm_plugins)}")

    return not (is_missing_env_vars or is_missing_programs or is_missing_helm_plugins)

def unified_diff(before, after, filename):
    diff = difflib.unified_diff(before, after, fromfile=filename, tofile=filename)
    for line in diff:
        if line.startswith('+'):
            yield colored(line, "green")
        elif line.startswith('-'):
            yield colored(line, "red")
        elif line.startswith('^'):
            yield colored(line, "blue")
        else:
            yield line


class NotKubernetesEnvironment:
    original = None

    def __init__(self, *envs):
        self.envs = envs
        self.original = settings.k8s_environments.copy()

    def __enter__(self):
        settings.k8s_environments = list(filter(lambda x: x not in self.envs, self.original))

    def __exit__(self, exc_type, exc_val, exc_tb):
        settings.k8s_environments = self.original.copy()


