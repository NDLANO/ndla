import re
from dataclasses import dataclass

import git

from .. import ndla_settings as settings
from ..docker_tags import COMMIT_TAG_PATTERN, short_tag
from ..ndla_utils import confirm, info_message, warning_message

_BREAKING_HEADER_RE = re.compile(
    r"^(?:[*-]\s+)?(?P<header>[A-Za-z]+(?:\([^)]*\))?!:.*)$"
)
_NOTICE_TRAILER_RE = re.compile(
    r"^(?P<token>BREAKING[ -]CHANGE|BREAKING|DEPLOY[ -]NOTICE)\s*:\s*(?P<text>.*)$",
    re.IGNORECASE,
)
_TRAILER_LIKE_RE = re.compile(r"^[A-Za-z][A-Za-z0-9-]*:\s")


@dataclass(frozen=True)
class CommitNotice:
    kind: str
    text: str


@dataclass(frozen=True)
class FlaggedCommit:
    sha: str
    subject: str
    notices: list[CommitNotice]
    rolled_back: bool = False


class DeployNoticeLookupError(Exception):
    pass


class CommitNotFoundError(DeployNoticeLookupError):
    pass


def parse_commit_notices(message: str) -> list[CommitNotice]:
    """Find conventional commit breaking markers and notice trailers in a commit message."""
    notices: list[CommitNotice] = []
    lines = message.splitlines()
    index = 0
    while index < len(lines):
        is_subject = index == 0
        line = lines[index].strip()
        index += 1

        trailer = _NOTICE_TRAILER_RE.match(line)
        if trailer:
            text_lines = [trailer.group("text").strip()]
            while index < len(lines):
                next_line = lines[index].strip()
                if (
                    not next_line
                    or _TRAILER_LIKE_RE.match(next_line)
                    or _NOTICE_TRAILER_RE.match(next_line)
                ):
                    break
                text_lines.append(next_line)
                index += 1
            kind = re.sub(r"[ -]+", " ", trailer.group("token").upper())
            notices.append(
                CommitNotice(kind, "\n".join(text for text in text_lines if text))
            )
            continue

        header = _BREAKING_HEADER_RE.match(line)
        if header:
            text = "" if is_subject else header.group("header")
            notices.append(CommitNotice("BREAKING", text))

    return notices


def monorepo_side(component: str) -> str | None:
    """Return the top level monorepo directory a component lives in, if any."""
    return next(
        (
            side
            for side, components in settings.monorepo_components.items()
            if component in components
        ),
        None,
    )


def relevant_pathspecs(component: str) -> list[str]:
    """Pathspecs for what can affect the component: its own code, shared code on its side and repo root files."""
    side = monorepo_side(component)
    excluded = [
        other_side for other_side in settings.monorepo_components if other_side != side
    ]
    if side is not None:
        excluded += [
            f"{side}/{other}"
            for other in settings.monorepo_components[side]
            if other != component
        ]
    return ["."] + [f":(exclude){path}" for path in excluded]


def is_checkable(component: str, old_tag: str, new_tag: str) -> bool:
    return (
        monorepo_side(component) is not None
        and old_tag != new_tag
        and bool(COMMIT_TAG_PATTERN.fullmatch(old_tag))
        and bool(COMMIT_TAG_PATTERN.fullmatch(new_tag))
    )


class MonorepoHistory:
    """Commit history of the local monorepo checkout, fetching from origin when a commit is missing."""

    def __init__(self, repo: git.Repo):
        self.repo = repo
        self._fetched = False

    @classmethod
    def open(cls) -> "MonorepoHistory":
        root = settings.monorepo_root
        if not root:
            raise DeployNoticeLookupError(
                "no local checkout of the monorepo found. Check it out in $NDLA_HOME/ndla or set NDLA_MONOREPO"
            )
        try:
            repo = git.Repo(root)
        except (git.InvalidGitRepositoryError, git.NoSuchPathError) as exc:
            raise DeployNoticeLookupError(f"'{root}' is not a git repository") from exc

        if repo.git.rev_parse("--is-shallow-repository") == "true":
            raise DeployNoticeLookupError(
                f"'{root}' is a shallow clone. Run `git fetch --unshallow` there"
            )
        return cls(repo)

    def _rev_parse(self, rev: str) -> str | None:
        try:
            return str(
                # In a partial clone, git would download the history again to find a missing full hash
                self.repo.git.rev_parse(
                    "--verify",
                    "--quiet",
                    f"{rev}^{{commit}}",
                    env={"GIT_NO_LAZY_FETCH": "1"},
                )
            )
        except git.GitCommandError:
            return None

    def resolve(self, rev: str) -> git.Commit:
        sha = self._rev_parse(rev)
        if sha is None and not self._fetched:
            info_message(f"Fetching origin in '{self.repo.working_dir}' to find {rev}.")
            self._fetched = True
            try:
                self.repo.git.fetch("--quiet", "origin")
            except git.GitCommandError as exc:
                raise DeployNoticeLookupError(
                    f"fetching origin in '{self.repo.working_dir}' failed: {exc.stderr.strip()}"
                ) from exc
            sha = self._rev_parse(rev)
        if sha is None:
            raise CommitNotFoundError(
                f"commit {rev} not found in '{self.repo.working_dir}', even after fetching origin"
            )
        return self.repo.commit(sha)


def find_deploy_notices(
    component: str,
    old_tag: str,
    new_tag: str,
    history: MonorepoHistory | None = None,
) -> list[FlaggedCommit]:
    """List flagged monorepo commits between two deployed tags that are relevant for the component."""
    if not is_checkable(component, old_tag, new_tag):
        return []

    history = history or MonorepoHistory.open()
    old = history.resolve(old_tag)
    new = history.resolve(new_tag)
    rolled_back = history.repo.is_ancestor(new, old)
    base, head = (new, old) if rolled_back else (old, new)

    try:
        commits = list(
            history.repo.iter_commits(
                f"{base.hexsha}..{head.hexsha}",
                paths=relevant_pathspecs(component),
                full_history=True,
                reverse=True,
            )
        )
    except git.GitCommandError as exc:
        raise DeployNoticeLookupError(
            f"listing commits failed: {exc.stderr.strip()}"
        ) from exc

    flagged: list[FlaggedCommit] = []
    for commit in commits:
        message = (
            commit.message
            if isinstance(commit.message, str)
            else commit.message.decode("utf-8", "replace")
        )
        notices = parse_commit_notices(message)
        if notices:
            flagged.append(
                FlaggedCommit(
                    sha=commit.hexsha,
                    subject=message.splitlines()[0] if message else "",
                    notices=notices,
                    rolled_back=rolled_back,
                )
            )
    return flagged


def format_deploy_notices(
    component: str, old_tag: str, new_tag: str, flagged: list[FlaggedCommit]
) -> str:
    rolled_back = any(commit.rolled_back for commit in flagged)
    action = "rolls back" if rolled_back else "includes"
    lines = [
        f"WARNING: {component} {short_tag(old_tag)} -> {short_tag(new_tag)} {action} commits flagged as breaking or with deploy notices:"
    ]
    for commit in flagged:
        lines.append(f"    {commit.sha[:7]} {commit.subject}")
        for notice in commit.notices:
            text = notice.text.replace("\n", "\n" + " " * 8)
            lines.append(
                f"        {notice.kind}: {text}" if text else f"        {notice.kind}"
            )
    return "\n".join(lines)


def report_deploy_notices(ranges: list[tuple[str, str, str]]) -> bool:
    """Print flagged commits for each (component, old_tag, new_tag) and return whether any were found."""
    checkable = [r for r in ranges if is_checkable(*r)]
    if not checkable:
        return False

    try:
        history = MonorepoHistory.open()
    except DeployNoticeLookupError as exc:
        warning_message(
            f"Could not check for breaking changes or deploy notices: {exc}"
        )
        return False

    found = False
    for component, old_tag, new_tag in checkable:
        try:
            flagged = find_deploy_notices(component, old_tag, new_tag, history)
        except DeployNoticeLookupError as exc:
            warning_message(
                f"Could not check {component} {short_tag(old_tag)} -> {short_tag(new_tag)} for breaking changes or deploy notices: {exc}"
            )
            continue
        if flagged:
            found = True
            warning_message(format_deploy_notices(component, old_tag, new_tag, flagged))
    return found


def confirm_deploy_notices(message: str) -> bool:
    try:
        return confirm(message, default=False)
    except EOFError:
        return False
