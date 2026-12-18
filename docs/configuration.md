# Configuration

General configuration is grouped in the `[tool.bumpversion]` section of pyproject.toml.

## Simple configuration

```toml
[tool.bumpversion]
current_version = "1.2.3"
allowed_branches = [
    "main",
]

[[tool.bumpversion.files]]
filename = "README.md"
```

### `commit`
  _**[optional]**_<br />
  **default**: True

  Commit version replacement changes to the configured files.

  Only the files bumpversion modified, the paths returned by hooks and
  [`commit_extra`](#commit_extra) are committed. Anything else that was already
  staged stays staged, out of the release commit.

  Also available as `--commit/--no-commit` (e.g. `bumpversion 1.2.3 --commit`)

### `tag`
  _**[optional]**_<br />
  **default**: True

  Tag the committed changes with the new version.

  If tagging fails (for example the tag already exists), the release commit is
  undone again, keeping any uncommitted changes in the working tree.

  Also available as `--tag/--no-tag` (e.g. `bumpversion 1.2.3 --tag`)

### `allow_dirty`
  _**[optional]**_<br />
  **default**: False

  Don't abort if the current branch contains uncommitted changes

  Also available as `--allow-dirty` (e.g. `bumpversion 1.2.3 --allow-dirty`)

### `allow_missing`
  _**[optional]**_<br />
  **default**: False

  Don't abort if the local and remote branches are out of sync.

  Also available as `--allow-missing` (e.g. `bumpversion 1.2.3 --allow-missing`)

### `version_string`
  _**[optional]**_<br />
  **default**: `v{new_version}`

  Format for the version tag, this will be passed into commit messages.

  Example:

```toml
[tool.bumpversion]
version_string = "{new_version}"
```

### `commit_extra`
  _**[optional]**_<br />
  **default**: None

  Additional file(s) to commit even if `bumpversion` has not modified them
  itself. Useful if another tool has modified a file in a previous pipeline
  step.

  Example:

```toml
[tool.bumpversion]
commit_extra = [
    "CHANGELOG.md",
]
```

### `allowed_branches`
  _**[optional]**_<br />
  **default**: None

  Prevent version being bumped if the current branch is not in the
  supplied list. By default all branches are allowed.

  A release always needs a branch checked out: on a detached HEAD bumpversion
  stops with an error.

  Example:

```toml
[tool.bumpversion]
allowed_branches = [
  "main",
  "develop",
]
```

### `hooks`
  _**[optional]**_<br />
  **default**: None

  Run additional hooks when generating a release, this allows regenerating
  automated documentation during release process, for example. Each hook is a
  `module:attribute` path to a function, where the attribute may be nested
  (`path.to.module:Class.method`). See [Hooks](hooks.md) for the function's
  signature.

  Example:

```toml
[tool.bumpversion]
hooks = [
  "path.to.module:hook_function",
]
```

### `custom`
  _**[optional]**_<br />
  **default**: None

  Arbitrary configuration that can be used in hooks.

  Example:

```toml
[tool.bumpversion.custom]
key = "value"
a_list = ["key", "key2"]
```

## Versioning

Versioning configuration is very similar to
[bump-my-version](https://github.com/callowayproject/bump-my-version?tab=readme-ov-file#semantic-versioning-example),
but with a few simplifications.

The default configuration will support the typical semver use case of `X.Y.Z`
version strings.

### `current_version`
  _**[required]**_

  The minimum required configuration to manage versions is the current version.
  It is always updated in pyproject.toml, and needs no `files` entry.

```toml
[tool.bumpversion]
current_version = "1.2.3"
```

### `files`
  _**[optional]**_<br />
  **default**: None

  If multiple files have the current version string in them, they can be
  configured for replacement. Each table takes a `filename`, relative to the
  directory bumpversion runs in, and an optional `pattern`.

  A pattern replaces **every** match in its file. Where the version string can
  safely be replaced everywhere with the default pattern `{version}`, use:

```toml
[[tool.bumpversion.files]]
filename = "README.md"
```

  For files that might contain other version strings that could match and
  shouldn't be updated (a dependency pinned to the same version, for example),
  configure a narrower pattern. `{version}` is replaced with the current
  version to search for, and with the new version to write.

```toml
[[tool.bumpversion.files]]
filename = "pyproject.toml"
pattern = 'version = "{version}"'
```

  A file can be listed more than once to apply several patterns to it. Each
  pattern must change the file, otherwise the release stops with an error, as
  it does for a table without `filename` or with an unknown key.

  Files are read and written as UTF-8, keeping their line endings. Every file
  is updated, or none is: the new contents are written beside each file first,
  and only moved into place once all of them are ready.
