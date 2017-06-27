import fabric.api
import os
import random
import string
import yaml
import datetime
from time import time
from fabric.context_managers import shell_env
from termcolor import colored
import csv

import ndla_settings as settings
from ssh_utils import NDLASSHTunnel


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
    # Note the '||'s on the fifth line; these are there to help with string formatting.
    command = ' '.join([
        'check_if_current_deploy_repo_is_up_to_date() { git -C "$NDLA_HOME/deploy" remote update > /dev/null;',
        'local current_branch="$(git branch | grep \* | cut -d \' \' -f2)";',
        'local commits_behind="$(git -C "$NDLA_HOME/deploy" rev-list --left-right --count origin/master...@ | grep -o -E \'^[0-9\S]*\')";',
        'if [ $commits_behind -gt 0 ];',
        'then echo "WARNING: Your current||deploy||branch \'$current_branch\' is||$commits_behind||commits behind \'master\'.";',
        'fi };',
        'check_if_current_deploy_repo_is_up_to_date'
    ])

    output = ""
    with shell_env(**os.environ), fabric.api.hide("running", "output"):
        output = fabric.api.local(command, capture=True)

    if output != "":
        output_split = output.split('||')
        formatted_output = ' '.join([
            colored(output_split[0], 'yellow'),
            colored(output_split[1], 'yellow', attrs=["bold"]),
            colored(output_split[2], 'yellow'),
            colored(output_split[3], 'yellow', attrs=["bold"]),
            colored(output_split[4], 'yellow')
        ])
        print formatted_output


def env_folders():
    return [name for name in os.listdir(settings.environments_path) if not name == 'config' and
            os.path.isdir(os.path.join(settings.environments_path, name))]


def environment_state_path(environment):
    return os.path.join(settings.environments_path, environment)


def get_all_local_components():
    components_config = yaml.load(file(settings.local_docker_config_file, "r"))
    return components_config["services"].keys()


def get_all_aws_components():
    return [name.partition(".")[0] for name in os.listdir(settings.remote_docker_config_folder) if
            not name in ['standard-component.yml', 'migration-api.yml']]


def get_component_in_current_dir():
    curdir = os.getcwd()
    containingdir = os.path.dirname(curdir)
    return os.path.relpath(curdir, containingdir)


def run_local(command, env_vars=None):
    if not env_vars:
        env_vars = {}

    with shell_env(**env_vars):
        output = fabric.api.local(command, capture=True)

    print output
    return output


def password_with_length(length):
    return ''.join(random.choice(string.ascii_letters + string.digits) for _ in range(length))


def fail_with_message(message):
    print colored(u">>> {}".format(message), "red")
    exit(1)


def error_message(message):
    print colored(u">>> {}".format(message), "red")


def milestone_message(message):
    print colored(u">>> {}".format(message), "green")


def warning_message(message):
    print colored(u">>> {}".format(message), "yellow")

def info_message(message):
    print colored(u">>> {}".format(message), "white", attrs=["bold"])

class cd:
    def __init__(self, path):
        self.path = os.path.expanduser(path)

    def __exit__(self, etype, value, traceback):
        os.chdir(self.old_path)

    def __enter__(self):
        self.old_path = os.getcwd()
        os.chdir(self.path)


class ProgressReport:
    def __init__(self, print_progress_for_every_n_item = 10):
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
            return "Imported {} items in {} seconds. Finished on {}".format(self.__total_num_items, duration, datetime.datetime.now())

        return "Imported {}/{} items in {:.1f} seconds. {:.2f} items per second. Estimated end time is {}".format(self.__items_processed,
                                                                                                                  self.__total_num_items,
                                                                                                                  duration,
                                                                                                                  tempo,
                                                                                                                  estimate)
# Make the user select a number in the range start-end.
# If the user passes an empty line, default is returned
def get_selection(message, start, end, default=0):
    print "{} ({}-{})[{}]:".format(message, start, end, default),
    selection = raw_input()
    selection = default if len(selection) == 0 else int(selection)

    if selection > end or selection < start:
        print "Enter a number between %d and %d" % (start, end)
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
    for header in header_indexes.keys():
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
        rows = [map(lambda x: x.decode("utf-8").strip(), row) for row in reader]
        headers = rows.pop(0)

        return [__row_to_dict(row, headers) for row in rows]

