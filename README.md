# systemd-creds-keyring

<!-- WISWA-GENERATED-README:START -->

[![Python versions](https://img.shields.io/pypi/pyversions/systemd-creds-keyring.svg?color=blue&logo=python&logoColor=white)](https://www.python.org/)
[![PyPI - Version](https://img.shields.io/pypi/v/systemd-creds-keyring)](https://pypi.org/project/systemd-creds-keyring/)
[![GitHub tag (with filter)](https://img.shields.io/github/v/tag/Tatsh/systemd-creds-keyring)](https://github.com/Tatsh/systemd-creds-keyring/tags)
[![License](https://img.shields.io/github/license/Tatsh/systemd-creds-keyring)](https://github.com/Tatsh/systemd-creds-keyring/blob/master/LICENSE.txt)
[![GitHub commits since latest release (by SemVer including pre-releases)](https://img.shields.io/github/commits-since/Tatsh/systemd-creds-keyring/v0.1.0/master)](https://github.com/Tatsh/systemd-creds-keyring/compare/v0.1.0...master)
[![CodeQL](https://github.com/Tatsh/systemd-creds-keyring/actions/workflows/codeql.yml/badge.svg)](https://github.com/Tatsh/systemd-creds-keyring/actions/workflows/codeql.yml)
[![QA](https://github.com/Tatsh/systemd-creds-keyring/actions/workflows/qa.yml/badge.svg)](https://github.com/Tatsh/systemd-creds-keyring/actions/workflows/qa.yml)
[![Tests](https://github.com/Tatsh/systemd-creds-keyring/actions/workflows/tests.yml/badge.svg)](https://github.com/Tatsh/systemd-creds-keyring/actions/workflows/tests.yml)
[![Coverage Status](https://coveralls.io/repos/github/Tatsh/systemd-creds-keyring/badge.svg?branch=master)](https://coveralls.io/github/Tatsh/systemd-creds-keyring?branch=master)
[![Dependabot](https://img.shields.io/badge/Dependabot-enabled-blue?logo=dependabot)](https://github.com/dependabot)
[![Documentation Status](https://readthedocs.org/projects/systemd-creds-keyring/badge/?version=latest)](https://systemd-creds-keyring.readthedocs.org/?badge=latest)
[![mypy](https://www.mypy-lang.org/static/mypy_badge.svg)](https://mypy-lang.org/)
[![uv](https://img.shields.io/badge/uv-261230?logo=astral)](https://docs.astral.sh/uv/)
[![pytest](https://img.shields.io/badge/pytest-zz?logo=Pytest&labelColor=black&color=black)](https://docs.pytest.org/en/stable/)
[![Ruff](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/v2.json)](https://github.com/astral-sh/ruff)
[![Downloads](https://static.pepy.tech/badge/systemd-creds-keyring/month)](https://pepy.tech/project/systemd-creds-keyring)
[![Stargazers](https://img.shields.io/github/stars/Tatsh/systemd-creds-keyring?logo=github&style=flat)](https://github.com/Tatsh/systemd-creds-keyring/stargazers)
[![pre-commit.ci status](https://results.pre-commit.ci/badge/github/Tatsh/systemd-creds-keyring/master.svg)](https://results.pre-commit.ci/latest/github/Tatsh/systemd-creds-keyring/master)
[![Prettier](https://img.shields.io/badge/Prettier-black?logo=prettier)](https://prettier.io/)

[![@Tatsh](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fpublic.api.bsky.app%2Fxrpc%2Fapp.bsky.actor.getProfile%2F%3Factor=did%3Aplc%3Auq42idtvuccnmtl57nsucz72&query=%24.followersCount&label=Follow+%40Tatsh&logo=bluesky&style=social)](https://bsky.app/profile/Tatsh.bsky.social)
[![Buy Me A Coffee](https://img.shields.io/badge/Buy%20Me%20a%20Coffee-Tatsh-black?logo=buymeacoffee)](https://buymeacoffee.com/Tatsh)
[![Libera.Chat](https://img.shields.io/badge/Libera.Chat-Tatsh-black?logo=liberadotchat)](irc://irc.libera.chat/Tatsh)
[![Mastodon Follow](https://img.shields.io/mastodon/follow/109370961877277568?domain=hostux.social&style=social)](https://hostux.social/@Tatsh)
[![Patreon](https://img.shields.io/badge/Patreon-Tatsh2-F96854?logo=patreon)](https://www.patreon.com/Tatsh2)

<!-- WISWA-GENERATED-README:STOP -->

Keyring backend for systemd service credentials.

## Installation

```shell
pip install systemd-creds-keyring
```

## Storing secrets

Secrets live in one systemd credential named `keyring` that holds JSON shaped
`{service: {username: secret}}`. Encrypt it with `systemd-creds` and give it to a service:

```shell
echo '{"my-service": {"me": "secret"}}' |
  systemd-creds encrypt --name=keyring - /etc/credstore.encrypted/my-keyring
```

```ini
[Service]
LoadCredentialEncrypted = keyring:/etc/credstore.encrypted/my-keyring
```

The backend reads the credential systemd passes to the service. To also write, or to use the
backend outside a service, point it at the encrypted file; the backend then reads and writes that
file with `systemd-creds`. Set `KEYRING_SYSTEMD_CREDS_FILE`, or, as an alternative to the
environment variable, set `file` in keyring's configuration file (see
[Configuration file](#configuration-file)). The variable wins when both are set. A running service
sees a write after its next restart unless it also reads the encrypted file. The backend is only
usable while the credential is present or an encrypted file is configured.

## Usage

Select the backend explicitly by its full name, `systemd_creds_keyring.Keyring`.

### Command line

Pass it to the `keyring` command with `-b`:

```shell
keyring -b systemd_creds_keyring.Keyring get my-service me
KEYRING_SYSTEMD_CREDS_FILE=/etc/credstore.encrypted/my-keyring \
  keyring -b systemd_creds_keyring.Keyring set my-service me
```

Or set it once for every program that uses `keyring`:

```shell
export PYTHON_KEYRING_BACKEND=systemd_creds_keyring.Keyring
keyring get my-service me
```

### Configuration file

Instead of environment variables, both settings can go in keyring's configuration file,
`~/.config/python_keyring/keyringrc.cfg` (`$XDG_CONFIG_HOME/python_keyring/keyringrc.cfg`; run
`keyring diagnose` to see the path on your system):

```ini
[backend]
default-keyring = systemd_creds_keyring.Keyring

[systemd_creds_keyring]
file = /etc/credstore.encrypted/my-keyring
```

With this file, a plain `keyring get my-service me` uses the backend, and every program that uses
`keyring` picks it up too.

### API

Make it the default keyring:

```python
import keyring
from systemd_creds_keyring import Keyring

keyring.set_keyring(Keyring())
password = keyring.get_password('my-service', 'me')
```

Or use an instance directly without changing the default:

```python
from systemd_creds_keyring import Keyring

password = Keyring().get_password('my-service', 'me')
```
