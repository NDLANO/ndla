import json
import shlex
import subprocess
from typing import Any

from ..kubectl import Kubectl, Secrets, get_config_env
from ..ndla_utils import fail_with_message
from .manifests import JsonPatch, Manifest
from .session import JOB_ANNOTATION, RESTORE_ANNOTATION


class DevKubectl(Kubectl):
    def _kubectl(
        self, args: str, input_text: str | None = None, check: bool = True
    ) -> subprocess.CompletedProcess[str]:
        result = subprocess.run(
            self._build_command(args),
            input=input_text,
            capture_output=True,
            text=True,
            env=get_config_env(self.context),
            check=False,
        )
        if check and result.returncode != 0:
            fail_with_message(
                f"kubectl {args} failed: {(result.stderr or result.stdout).strip()}"
            )
        return result

    def apply_objects(self, objects: list[Manifest]) -> list[Manifest]:
        document = {"apiVersion": "v1", "kind": "List", "items": objects}
        result = self._kubectl("apply -o json -f -", input_text=json.dumps(document))
        applied: Manifest = json.loads(result.stdout)
        if applied.get("kind") == "List":
            items: list[Manifest] = applied.get("items", [])
            return items
        return [applied]

    def get_optional(self, kind: str, name: str) -> Manifest | None:
        result = self._kubectl(f"get {kind} {name} -o json --ignore-not-found")
        if not result.stdout.strip():
            return None
        found: Manifest = json.loads(result.stdout)
        return found

    def list_by_label(self, kind: str, selector: str) -> list[Manifest]:
        result = self._kubectl(f"get {kind} -l {selector} -o json")
        items: list[Manifest] = json.loads(result.stdout).get("items", [])
        return items

    def list_all(self, kind: str) -> list[Manifest]:
        result = self._kubectl(f"get {kind} -o json")
        items: list[Manifest] = json.loads(result.stdout).get("items", [])
        return items

    def patch_json(self, kind: str, name: str, patch: JsonPatch | str) -> bool:
        body = patch if isinstance(patch, str) else json.dumps(patch)
        result = self._kubectl(
            f"patch {kind} {name} --type=json -p {shlex.quote(body)}", check=False
        )
        return result.returncode == 0

    def redirected_services(self) -> list[Manifest]:
        return [
            service
            for service in self.list_all("services")
            if JOB_ANNOTATION in (service["metadata"].get("annotations") or {})
        ]

    def restore_service(self, service: Manifest) -> bool:
        annotations: dict[str, str] = service["metadata"].get("annotations") or {}
        patch = annotations.get(RESTORE_ANNOTATION)
        if not patch:
            return False
        return self.patch_json("service", service["metadata"]["name"], patch)

    def delete_job(
        self, name: str, cascade: str = "background", wait: bool = False
    ) -> None:
        self._kubectl(
            f"delete job {name} --ignore-not-found --cascade={cascade} "
            f"--wait={'true' if wait else 'false'}",
            check=False,
        )

    def configmap_data(self, name: str) -> dict[str, str]:
        configmap = self.get_optional("configmap", name)
        data: dict[str, str] = (configmap or {}).get("data") or {}
        return data

    def secret_data(self, name: str) -> dict[str, str]:
        secret: dict[str, Any] = Secrets(self.context).get(name)
        data: dict[str, str] = secret.get("data") or {}
        return data

    def port_forward_command(
        self, pod: str, local_port: int, pod_port: int
    ) -> list[str]:
        return self._build_command(f"port-forward pod/{pod} {local_port}:{pod_port}")
