from unittest import mock

import git
import pytest

from bumpversion_slim import errors
from bumpversion_slim import git as vcs
from bumpversion_slim.config import Config
from bumpversion_slim.context import Context
from bumpversion_slim.git import Git


@pytest.fixture
def context():
    return Context(Config(current_version="0.1.0"))


@pytest.fixture
def repo(git_repo):
    path = git_repo.workspace
    f = path / "hello.txt"
    f.write_text("hello world!")

    git_repo.run("git add hello.txt")
    git_repo.api.index.commit("initial commit")

    git_repo.api.create_tag("0.0.1")

    f.write_text("hello world! v2")
    git_repo.run("git add hello.txt")
    git_repo.api.index.commit("update")

    git_repo.api.create_tag("0.0.2")

    return git_repo


@pytest.fixture
def remote(repo):
    """The remote tracking branch origin/main, in step with main (as after a push or fetch)."""
    repo.run("git update-ref refs/remotes/origin/main HEAD")
    return repo


def test_init_no_repo(context):
    with pytest.raises(errors.GitError, match="No git repository found"):
        Git(context)


def test_get_current_info_branch(repo, monkeypatch, context):
    monkeypatch.setattr(vcs.git.Repo, "iter_commits", mock.Mock(return_value=[]))
    path = repo.workspace
    f = path / "hello.txt"

    f.write_text("hello world! v3")

    info = Git(context).get_current_info()

    assert info["branch"] == "main"


@pytest.mark.usefixtures("repo")
def test_get_current_info_clean(monkeypatch, context):
    monkeypatch.setattr(vcs.git.Repo, "iter_commits", mock.Mock(return_value=[]))
    info = Git(context).get_current_info()

    assert info["dirty"] is False


def test_get_current_info_dirty(repo, monkeypatch, context):
    monkeypatch.setattr(vcs.git.Repo, "iter_commits", mock.Mock(return_value=[]))
    path = repo.workspace
    f = path / "hello.txt"

    f.write_text("hello world! v3")

    info = Git(context).get_current_info()

    assert info["dirty"] is True


@pytest.mark.usefixtures("repo")
def test_get_current_info_no_remote_branch(context):
    info = Git(context).get_current_info()

    assert info["missing_local"] is False
    assert info["missing_remote"] is True


@pytest.mark.usefixtures("remote")
def test_get_current_info_in_sync(context):
    info = Git(context).get_current_info()

    assert info["missing_local"] is False
    assert info["missing_remote"] is False


@pytest.mark.usefixtures("remote")
def test_get_current_info_missing_remote(repo, context):
    repo.api.index.commit("not pushed")

    info = Git(context).get_current_info()

    assert info["missing_local"] is False
    assert info["missing_remote"] is True


@pytest.mark.usefixtures("remote")
def test_get_current_info_missing_local(repo, context):
    repo.run("git reset -q --hard HEAD~1")

    info = Git(context).get_current_info()

    assert info["missing_local"] is True
    assert info["missing_remote"] is False


@pytest.mark.usefixtures("remote")
@pytest.mark.parametrize("failing_call", [0, 1])
def test_get_current_info_error(monkeypatch, context, failing_call):
    real_iter_commits = vcs.git.Repo.iter_commits
    calls = []

    def iter_commits(self, *args, **kwargs):
        calls.append(args)
        if len(calls) - 1 == failing_call:
            cmd = "git rev-list"
            raise vcs.git.GitCommandError(cmd)
        return real_iter_commits(self, *args, **kwargs)

    monkeypatch.setattr(vcs.git.Repo, "iter_commits", iter_commits)

    with pytest.raises(errors.GitError, match="Unable to determine missing commit status"):
        Git(context).get_current_info()


def test_get_current_info_detached_head(repo, context):
    repo.run("git checkout -q --detach")

    with pytest.raises(errors.GitError, match="HEAD is detached"):
        Git(context).get_current_info()


def test_add_paths_stages_changes_for_commit(repo, context):
    path = repo.workspace
    f = path / "hello.txt"
    f.write_text("hello world! v3")
    assert "Changes not staged for commit" in repo.run("git status")

    Git(context).add_paths(["hello.txt"])

    assert "Changes not staged for commit" not in repo.run("git status")


def test_add_paths_dry_run(repo, context):
    path = repo.workspace
    f = path / "hello.txt"
    f.write_text("hello world! v3")

    Git(context, dry_run=True).add_paths(["hello.txt"])

    assert "Changes not staged for commit" in repo.run("git status")


def test_commit_adds_message_with_version_string(repo, context):
    path = repo.workspace
    f = path / "hello.txt"
    f.write_text("hello world! v3")
    repo.run("git add hello.txt")

    Git(context).commit("current_version", "new_version", "version_tag")

    assert (
        repo.api.head.commit.message
        == "chore(release): Generate new_version release\n\nBump version: current_version → new_version\n"
    )


def test_commit_with_paths(repo, context):
    path = repo.workspace
    f = path / "hello.txt"
    f.write_text("hello world! v3")

    Git(context).commit("current_version", "new_version", "version_tag", ["hello.txt"])

    assert (
        repo.api.head.commit.message
        == "chore(release): Generate new_version release\n\nBump version: current_version → new_version\n"
    )


def test_commit_dry_run(repo, context):
    path = repo.workspace
    f = path / "hello.txt"
    f.write_text("hello world! v3")

    Git(context, dry_run=True).commit("current_version", "new_version", "version_tag", ["hello.txt"])

    assert "Changes not staged for commit" in repo.run("git status")


def test_commit_no_changes_staged(repo, context):
    path = repo.workspace
    f = path / "hello.txt"
    f.write_text("hello world! v3")

    with pytest.raises(errors.GitError) as e:
        Git(context).commit("current_version", "new_version", "version_tag")

    assert "Changes not staged for commit" in str(e.value)


def test_commit(repo, context):
    path = repo.workspace
    f = path / "hello.txt"
    f.write_text("hello world! v3")
    repo.run("git add hello.txt")
    repo.api.index.commit("commit log")

    f.write_text("hello world! v4")
    repo.run("git add hello.txt")

    Git(context).commit("0.0.2", "0.0.3", "v0.0.3")

    assert repo.api.head.commit.message == "chore(release): Generate 0.0.3 release\n\nBump version: 0.0.2 → 0.0.3\n"
    assert git.TagReference(repo, path="refs/tags/v0.0.3") in repo.api.refs


def test_commit_no_tag(repo, context):
    path = repo.workspace
    f = path / "hello.txt"
    f.write_text("hello world! v3")
    repo.run("git add hello.txt")
    repo.api.index.commit("commit log")

    f.write_text("hello world! v4")
    repo.run("git add hello.txt")

    Git(context, tag=False).commit("0.0.2", "0.0.3", "v0.0.3")

    assert repo.api.head.commit.message == "chore(release): Generate 0.0.3 release\n\nBump version: 0.0.2 → 0.0.3\n"
    assert git.TagReference(repo, path="refs/tags/v0.0.3") not in repo.api.refs


def test_commit_reverts_on_tag_failure(repo, context):
    path = repo.workspace
    f = path / "hello.txt"
    f.write_text("hello world! v3")
    repo.run("git add hello.txt")
    repo.api.index.commit("commit log")

    f.write_text("hello world! v4")
    repo.run("git add hello.txt")

    with pytest.raises(errors.GitError):
        Git(context).commit("0.0.1", "0.0.2", "0.0.2")

    assert repo.api.head.commit.message == "commit log"


@pytest.mark.usefixtures("repo")
def test_commit_no_changes(context):
    with pytest.raises(errors.GitError) as ex:
        Git(context).commit("0.0.2", "0.0.3", "v0.0.3")

    assert (
        str(ex.value)
        == """Unable to commit: Cmd('git') failed due to: exit code(1)
  cmdline: git commit --message=chore(release): Generate 0.0.3 release\n\nBump version: 0.0.2 → 0.0.3 --
  stdout: 'On branch main
nothing to commit, working tree clean'"""
    )


def test_revert(repo, context):
    path = repo.workspace
    f = path / "hello.txt"
    f.write_text("hello world! v3")
    repo.run("git add hello.txt")
    repo.api.index.commit("commit log")

    f.write_text("hello world! v4")
    repo.run("git add hello.txt")
    repo.api.index.commit("commit log 2")

    assert repo.api.head.commit.message == "commit log 2"

    Git(context).revert()

    assert repo.api.head.commit.message == "commit log"


def test_revert_dry_run(repo, context):
    path = repo.workspace
    f = path / "hello.txt"
    f.write_text("hello world! v3")
    repo.run("git add hello.txt")
    repo.api.index.commit("commit log")

    f.write_text("hello world! v4")
    repo.run("git add hello.txt")
    repo.api.index.commit("commit log 2")

    assert repo.api.head.commit.message == "commit log 2"

    Git(context, dry_run=True).revert()

    assert repo.api.head.commit.message == "commit log 2"


def test_commit_with_paths_leaves_other_staged_changes(repo, context):
    path = repo.workspace
    (path / "hello.txt").write_text("hello world! v3")
    (path / "other.txt").write_text("staged by the user")
    repo.run("git add other.txt")

    Git(context, tag=False).commit("0.0.2", "0.0.3", "v0.0.3", ["hello.txt"])

    assert sorted(repo.api.head.commit.stats.files) == ["hello.txt"]
    assert repo.run("git diff --cached --name-only") == "other.txt"


def test_commit_reverts_on_tag_failure_keeps_uncommitted_changes(repo, context):
    path = repo.workspace
    (path / "hello.txt").write_text("hello world! v3")
    other = path / "other.txt"
    other.write_text("tracked")
    repo.run("git add other.txt")
    repo.api.index.commit("commit log")
    other.write_text("uncommitted change")

    with pytest.raises(errors.GitError, match="Unable to tag"):
        Git(context).commit("0.0.1", "0.0.2", "0.0.2", ["hello.txt"])

    assert repo.api.head.commit.message == "commit log"
    # The release commit's change is undone, and the user's uncommitted change is kept.
    assert (path / "hello.txt").read_text() == "hello world! v2"
    assert other.read_text() == "uncommitted change"


@pytest.mark.usefixtures("repo")
def test_revert_failure(monkeypatch, context):
    git_ = Git(context)
    monkeypatch.setattr(
        git_.repo,
        "git",
        mock.Mock(reset=mock.Mock(side_effect=vcs.git.GitCommandError("git reset"))),
    )

    with pytest.raises(errors.GitError, match="Unable to revert the release commit"):
        git_.revert()


@pytest.fixture
def verbose_context():
    return Context(Config(current_version="0.1.0"), verbose=1)


def test_commit_dry_run_messages(repo, verbose_context, capsys):
    (repo.workspace / "hello.txt").write_text("hello world! v3")

    Git(verbose_context, dry_run=True).commit("0.0.2", "0.0.3", "v0.0.3", ["hello.txt"])

    out = capsys.readouterr().out
    assert "Would prepare" not in out
    assert (
        "Would commit to Git with message 'chore(release): Generate 0.0.3 release\n\nBump version: 0.0.2 → 0.0.3'"
        in out
    )
    assert "Would tag with version 'v0.0.3'" in out


def test_commit_disabled_messages(repo, verbose_context, capsys):
    (repo.workspace / "hello.txt").write_text("hello world! v3")

    Git(verbose_context, commit=False).commit("0.0.2", "0.0.3", "v0.0.3", ["hello.txt"])

    out = capsys.readouterr().out
    assert "Commit disabled, not committing to Git" in out
    assert "Would" not in out.replace("Would add", "")
    assert repo.api.head.commit.message == "update"


def test_tag_disabled_messages(repo, verbose_context, capsys):
    (repo.workspace / "hello.txt").write_text("hello world! v3")

    Git(verbose_context, tag=False).commit("0.0.2", "0.0.3", "v0.0.3", ["hello.txt"])

    out = capsys.readouterr().out
    assert "Tag disabled, not tagging version 'v0.0.3'" in out
    assert "Would" not in out
