import json
from typing import Any

from ..command import Command
from ..ndla_utils import get_selection, milestone_message, warning_message
from ..ssh_utils import format_server_list, get_running_ec2_instances


class KillServerCommand(Command):
    @staticmethod
    def help() -> str:
        return "Terminate a server instance in the selected environment"

    def start(self) -> None:  # pragma: no cover - interactive command
        instances = get_running_ec2_instances(self.args.env)
        meta: list[dict[str, Any]] = []
        for server in instances:
            instance = server["instance"]
            meta.append(
                {
                    "name": server["name"],
                    "ami id": instance.image_id,
                    "created": instance.launch_time,
                    "instance": instance,
                }
            )

        meta = sorted(meta, key=lambda x: str(x["name"]))

        print(format_server_list(meta))
        selection = get_selection("Select server to kill", 0, len(meta))

        instance_to_kill = meta[selection]
        warning_message(
            "Are you sure you would like to kill {}? (yes/no): ".format(
                list(instance_to_kill.values())
            )
        )
        choice = input().strip()

        if choice != "yes":
            milestone_message("Ok, I will not kill it")
            return
        milestone_message("Killing server")
        instance = instance_to_kill["instance"]
        kill_status = instance.terminate()
        print(json.dumps(kill_status, indent=4))
