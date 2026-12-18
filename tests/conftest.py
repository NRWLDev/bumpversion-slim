import os
import pathlib
import shlex

import git
import pytest
import tomli_w


@pytest.fixture
def cwd(tmp_path):
    orig = pathlib.Path.cwd()

    try:
        os.chdir(str(tmp_path))
        yield tmp_path
    finally:
        os.chdir(orig)


class GitRepo:
    """A git repository in a temporary workspace, with a GitPython handle in `api`."""

    def __init__(self, workspace: pathlib.Path) -> None:
        self.workspace = workspace
        self.api = git.Repo.init(workspace)

    def run(self, cmd: str) -> str:
        """Run a git command in the repository, returning its output."""
        return self.api.git.execute(shlex.split(cmd))


@pytest.fixture
def git_repo(tmp_path_factory):
    # A separate directory from `cwd`, so the pyproject.toml written by `config` is not part of the repository.
    repo = GitRepo(tmp_path_factory.mktemp("repo"))
    repo.run("git config user.email 'you@example.com'")
    repo.run("git config user.name 'Your Name'")
    repo.run("git checkout -b main")

    orig = pathlib.Path.cwd()

    try:
        os.chdir(str(repo.workspace))
        yield repo
    finally:
        os.chdir(orig)


@pytest.fixture
def config_factory(cwd):
    def factory(**config):
        p = cwd / "pyproject.toml"
        config["current_version"] = "0.0.0"

        data = {
            "tool": {
                "bumpversion": config,
            },
        }
        with p.open("wb") as f:
            tomli_w.dump(data, f)

    return factory


@pytest.fixture(autouse=True)
def config(config_factory):
    return config_factory()
