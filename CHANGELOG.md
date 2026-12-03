<!-- markdownlint-configure-file {"MD024": { "siblings_only": true } } -->

# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.1/), and this project
adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [unreleased]

## [0.1.0] - 2026-12-03

### Added

- The encrypted file can be set with `file` in the `[systemd_creds_keyring]` section of keyring's
  `keyringrc.cfg`, as an alternative to `KEYRING_SYSTEMD_CREDS_FILE`. The environment variable
  takes precedence.

### Changed

- The project is renamed to `systemd-creds-keyring` and the module to `systemd_creds_keyring`.
  The `keyrings` namespace package is gone, because `keyrings.alt` ships `keyrings/__init__.py`,
  which made `keyrings.systemd_creds` impossible to import alongside it. Select the backend as
  `systemd_creds_keyring.Keyring`.

## [0.0.1] - 2026-12-02

First version.

[unreleased]: https://github.com/Tatsh/systemd-creds-keyring/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/Tatsh/systemd-creds-keyring/compare/v0.0.1...v0.1.0
[0.0.1]: https://github.com/Tatsh/systemd-creds-keyring/releases/tag/v0.0.1
