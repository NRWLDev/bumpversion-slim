# Changelog

## v0.2.1 - 2026-12-19

### Bug fixes

- Require GitPython >= 3.2.1 [[5908720](https://github.com/NRWLDev/bumpversion-slim/commit/59087209fb4fcd3e23fd686b16128b888188f726)]

## v0.2.0 - 2026-12-18

### Bug fixes

- Separate the release commit subject and body with a blank line [#23](https://github.com/NRWLDev/bumpversion-slim/issues/23) [[6e56b10](https://github.com/NRWLDev/bumpversion-slim/commit/6e56b103e2363c11c7277581e3b4a2790a58f59c)]
- Run the release checks in a dry run, and exit from one place [#15](https://github.com/NRWLDev/bumpversion-slim/issues/15) [[943bbe2](https://github.com/NRWLDev/bumpversion-slim/commit/943bbe2a31816229dd9b86c7b11f9e11ce002b42)]
- Preserve encoding and line endings, and replace bumped files atomically [#14](https://github.com/NRWLDev/bumpversion-slim/issues/14) [[e51ae46](https://github.com/NRWLDev/bumpversion-slim/commit/e51ae460e817765853ee8569477473aa4c7e3494)]
- Keep uncommitted and staged changes out of the release, and handle detached HEAD [#13](https://github.com/NRWLDev/bumpversion-slim/issues/13) [[a2ce8f9](https://github.com/NRWLDev/bumpversion-slim/commit/a2ce8f927ecd48310586d0a86c77224bb3335a4f)]

### Documentation

- Bring the configuration and usage docs up to date, and untrack .coverage [#17](https://github.com/NRWLDev/bumpversion-slim/issues/17) [[75a6865](https://github.com/NRWLDev/bumpversion-slim/commit/75a686580d893aab04f6052665d85d6cfedb0e5e)]

### Features and Improvements

- **Breaking** Drop support for Python 3.10 [[df430d9](https://github.com/NRWLDev/bumpversion-slim/commit/df430d9102816b55a86739e9b78b09989afbcead)]

### Miscellaneous

- Configure typos to prevent release issues [[642e5d1](https://github.com/NRWLDev/bumpversion-slim/commit/642e5d1f0a87fd12fdf772234b3a4c7c96a9657f)]
- Replace pytest-git with a local git repository fixture [[960dce4](https://github.com/NRWLDev/bumpversion-slim/commit/960dce4847caf8bbae50067268661c050fadbcd3)]
- Refresh uv.lock dependencies and add Dependabot [[afc9ea7](https://github.com/NRWLDev/bumpversion-slim/commit/afc9ea7be6624664211e289a52f37df62d1f6c52)]
- Bump the package version in uv.lock on release [[dbc59fa](https://github.com/NRWLDev/bumpversion-slim/commit/dbc59fad53a7a25240edda9e885c53f559693869)]
- Drop redundant ruff ignores [[116823a](https://github.com/NRWLDev/bumpversion-slim/commit/116823a078287c324d22f00bf107ff282376366d)]
- Align ruff versions and drop preview formatting [[743d8e2](https://github.com/NRWLDev/bumpversion-slim/commit/743d8e25362170b31ccb792a66169fabfec9cf47)]
- Align git-cliff configuration with the other repositories [[78a2a5f](https://github.com/NRWLDev/bumpversion-slim/commit/78a2a5f912d392f9286d80dd5fcb9c50bbbd7045)]
- Move dev dependencies to a dependency group [[9e47edd](https://github.com/NRWLDev/bumpversion-slim/commit/9e47edd1d50863f4bed113574ec775ea18c07b13)]
- Upgrade ty to 1.x and use the astral ty pre-commit hook [[ba560de](https://github.com/NRWLDev/bumpversion-slim/commit/ba560decb986a7aab0776cb5b3e6f32962c03a31)]
- Drop macOS from most test matrices and cancel superseded runs [[e8b3e57](https://github.com/NRWLDev/bumpversion-slim/commit/e8b3e5703076ef6a2289237eb52b03e1c6f14bf0)]
- Set up Python 3.10 instead of 3.9 in workflows [[be264e3](https://github.com/NRWLDev/bumpversion-slim/commit/be264e3af660401ead7752712390506312ded469)]
- Remove redundant dependencies [[501b8c1](https://github.com/NRWLDev/bumpversion-slim/commit/501b8c166e4a6a958f3b6b4bed6b509ae9bbbdb8)]
- Add a pre-commit hook for commit validation [[96660dd](https://github.com/NRWLDev/bumpversion-slim/commit/96660dd6221bd80465cfcaab226b7423c5d108a3)]
- Include changelog output in release task. [[61cc94a](https://github.com/NRWLDev/bumpversion-slim/commit/61cc94a09e4d5d2918bd42d3553ef0f7fc82f34e)]

### Refactor

- Simplify hook loading and configuration, tidy small items and replace rtoml with tomllib [#16](https://github.com/NRWLDev/bumpversion-slim/issues/16) [[71ca0d5](https://github.com/NRWLDev/bumpversion-slim/commit/71ca0d50f1e723f783145b6067161c1e02791fa5)]

## v0.1.1 - 2026-03-08

### Documentation

- Add mkdocs.yml [[2ecc4e3](https://github.com/NRWLDev/bumpversion-slim/commit/2ecc4e3815c20932764821849512c627b6632f51)]

### Miscellaneous

- Updated generated commit message to conventional commit format [[bed7430](https://github.com/NRWLDev/bumpversion-slim/commit/bed74308b6492767de9513f79d05590fe2bc6a5d)]
- Add README page. [[a5e30d5](https://github.com/NRWLDev/bumpversion-slim/commit/a5e30d5d9ad58a8e02c8828247e9f81743520349)]

## v0.1.0 - 2026-03-07

### Documentation

- Update overview page. [[c3680e0](https://github.com/NRWLDev/bumpversion-slim/commit/c3680e0e072ffdf254fe8d326199d452460ea3ec)]
- Add documentation around usage and configuration. [[f7000fb](https://github.com/NRWLDev/bumpversion-slim/commit/f7000fb134461e1fd86da754a1e9144bb636892a)]

### Miscellaneous

- Add invoke tasks for installation, test and release management. [[955308e](https://github.com/NRWLDev/bumpversion-slim/commit/955308e9ab8699a1fb5c8f3f8e15605be018c31a)]
- Update tests to include config parameter in Context object. [[aba27d9](https://github.com/NRWLDev/bumpversion-slim/commit/aba27d918677cc477051c66134f42e263244faf3)]
- Add github action pipelines [[eff830a](https://github.com/NRWLDev/bumpversion-slim/commit/eff830a6130de32ebb870db91f69af9c504304b5)]
- Add initial test suite. [[5a32e46](https://github.com/NRWLDev/bumpversion-slim/commit/5a32e46df90de8c37b0684ac9f1063ec6e8a538a)]
- Add git-cliff, prek and bumpversion configuration. [[d93f8b4](https://github.com/NRWLDev/bumpversion-slim/commit/d93f8b4b2a8d0a79daacfff851b863a259a6b4e7)]
- Extracted version bumping pieces from changelog-gen library. [[220c89f](https://github.com/NRWLDev/bumpversion-slim/commit/220c89f4ddcdb11e33eee85024eccbaaa5399b12)]

<!-- generated by git-cliff -->
