from typing import Self

from .. import ndla_settings as settings
from ..ndla_utils import error_message


def _ecr_repo_url(image_name: str) -> str:
    return f"{settings.aws_accounts['prod']}.dkr.ecr.eu-central-1.amazonaws.com/{image_name}"


class ReleaseSummary:
    component_name: str
    repo_url: str
    tags: list[str]
    success: bool
    errors: list[str]
    warnings: list[str]
    image_name: str
    release_branch: str | None
    release_version: str | None
    platforms: list[str]
    skipped: bool

    def __init__(self, component_name: str, platforms: list[str]):
        self.component_name = component_name
        self.image_name = f"ndla/{component_name}"
        self.repo_url = _ecr_repo_url(self.image_name)
        self.platforms = platforms
        self.tags = []
        self.errors = []
        self.warnings = []
        self.release_branch = None
        self.release_version = None
        self.success = True
        self.skipped = False

    def with_tags(self, tags: list[str]) -> Self:
        self.tags.extend(tags)
        return self

    def with_skipped(self) -> Self:
        self.skipped = True
        return self

    def with_release_info(self, branch: str, version: str) -> Self:
        self.release_branch = branch
        self.release_version = version
        return self

    def with_error(self, msg: str) -> Self:
        error_message(msg)
        self.errors.append(msg)
        self.success = False
        return self

    def with_warning(self, msg: str) -> Self:
        self.warnings.append(msg)
        return self

    def __get_emoji(self) -> str:
        if not self.success:
            return "❌"
        if self.warnings:
            return "⚠️"
        return "✅"

    def to_markdown(self) -> str:
        status_emoji = self.__get_emoji()

        status_line = f"{status_emoji} {'Success' if self.success else 'Failed'} {'(with warnings)' if self.warnings else ''}"

        lines = [
            f"## {status_emoji} Release Summary",
            "",
            f"**Component:** `{self.component_name}`",
            f"**Version:** `{self.release_version}`",
            f"**Branch:** `{self.release_branch}`",
            f"**Image:** `{self.image_name}`",
            f"**Release status:** {status_line}",
            "",
            "**Pushed Docker tags:**",
            "",
        ]
        lines.extend([f"- `{self.image_name}:{tag}`" for tag in self.tags])
        lines.append("")
        if self.skipped:
            lines.append("### Note: Release was skipped.")
            lines.append("")
        if self.warnings:
            lines.append("### Warnings:")
            lines.append("")
            for warning in self.warnings:
                lines.append(f"- ⚠️ {warning}")
            lines.append("")
        return "\n".join(lines)
