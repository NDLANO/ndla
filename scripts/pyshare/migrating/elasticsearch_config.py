import subprocess
import tempfile

import yaml

from .MigrateCommand import MigrateCommand
from .. import ndla_settings as settings
from ..kubectl import Elasticsearch
from ..ndla_utils import env_folders, fail_with_message, confirm


class MigrateElasticsearchConfig(MigrateCommand):
    env = None

    @staticmethod
    def help():
        return "Migrate elasticsearch pod template from local config to remotes :^)"

    def confirm_diff(self, es_config, old, new):
        name = es_config['metadata']['name']

        with tempfile.NamedTemporaryFile(mode='w', suffix=".yml") as old_file:
            yaml.dump(old, old_file)

            with tempfile.NamedTemporaryFile(mode='w', suffix=".yml") as new_file:
                yaml.dump(new, new_file)
                p = subprocess.Popen(["diff", '-y', '--color=always', old_file.name, new_file.name], stdout=subprocess.PIPE)
                retcode = p.wait()
                if retcode != 0:
                    output = str(p.stdout.read(), 'utf-8')
                    print(output)
                else:
                    print(f"'{name}' ({old.get('name')}) matches provided template.")
                    return False
        return confirm(f"Apply changes to '{name}' ({old.get('name')})?")


    def migrate_node_template(self, node_template_file):
        es = Elasticsearch(self.env)
        any_changes = False
        y = es.get_yaml()
        for elasticsearch_instance in y['items']:
            nodesets = elasticsearch_instance['spec']['nodeSets']
            for nodeset in nodesets:
                template = node_template_file.get(nodeset.get('name'))
                if template:
                    new = {**nodeset, **template}
                    if not self.confirm_diff(elasticsearch_instance, nodeset, new):
                        continue
                    any_changes = True
                    nodeset.update(template)


        if any_changes:
            print(f"Would've applied")
            es.apply(y)

    def start(self):
        self.env = self.args.environment

        if self.env == settings:
            fail_with_message("Migrating elasticsearch config for local environment is not supported...")
            return 1

        if self.args.template_file:
            with open(self.args.template_file, "r") as f:
                template_file = yaml.safe_load(f)
                self.migrate_node_template(template_file)

        return 0


    @staticmethod
    def add_args(parser):
        parser.add_argument("environment", help="Environment to update elasticsearch configuration")
        parser.add_argument("--template-file", help="Point to file containing node template (See format in `elasticsearch_config.py`)")
        parser.description = MigrateElasticsearchConfig.help()

    @staticmethod
    def completion():
        return (env_folders(),)
# TODO: Somehow let the user know about yaml format
"""
```
data:
  podTemplate:
    spec:
      containers:
      - env:
        - name: ES_JAVA_OPTS
          value: -Xmx2g -Xms2g
        name: elasticsearch
        resources:
          requests:
            memory: 2.5Gi
      initContainers:
      - command:
        - sh
        - -c
        - sysctl -w vm.max_map_count=262144
        name: sysctl
        securityContext:
          privileged: true
          runAsUser: 0
master:
  podTemplate:
    spec:
      initContainers:
      - command:
        - sh
        - -c
        - sysctl -w vm.max_map_count=262144
        name: sysctl
        securityContext:
          privileged: true
          runAsUser: 0
client:
  podTemplate:
    spec:
      initContainers:
      - command:
        - sh
        - -c
        - sysctl -w vm.max_map_count=262144
        name: sysctl
        securityContext:
          privileged: true
          runAsUser: 0
```
"""
