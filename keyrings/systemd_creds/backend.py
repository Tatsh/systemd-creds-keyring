"""Keyring backend."""

from __future__ import annotations

from pathlib import Path
from tempfile import NamedTemporaryFile
from typing import Any
import json
import os
import subprocess as sp

from jaraco.classes import properties
from keyring.backend import KeyringBackend
from keyring.errors import PasswordDeleteError, PasswordSetError
from typing_extensions import override

__all__ = ('CREDENTIAL_NAME', 'FILE_ENV_VAR', 'Keyring')

CREDENTIAL_NAME = 'keyring'
"""Name of the credential the backend reads."""
FILE_ENV_VAR = 'KEYRING_SYSTEMD_CREDS_FILE'
"""
Environment variable specifying the encrypted credential file that receives writes.

:meta hide-value:
"""


def _credential_path() -> Path | None:
    if not (directory := os.environ.get('CREDENTIALS_DIRECTORY')):
        return None
    path = Path(directory) / CREDENTIAL_NAME
    return path if path.is_file() else None


def _encrypted_path() -> Path | None:
    return Path(value) if (value := os.environ.get(FILE_ENV_VAR)) else None


def _load() -> dict[str, dict[str, Any]]:
    if (path := _encrypted_path()) is not None and path.is_file():
        # ruff: ignore[start-process-with-partial-path]
        text = sp.run(('systemd-creds', 'decrypt', f'--name={CREDENTIAL_NAME}', str(path), '-'),
                      capture_output=True,
                      check=True,
                      text=True).stdout
    elif (path := _credential_path()) is not None:
        text = path.read_text(encoding='utf-8')
    else:
        return {}
    data: dict[str, dict[str, Any]] = json.loads(text)
    return data


def _save(data: dict[str, dict[str, Any]]) -> None:
    if (path := _encrypted_path()) is None:
        msg = f'Writing requires `{FILE_ENV_VAR}`.'
        raise PasswordSetError(msg)
    # ruff: ignore[start-process-with-partial-path]
    encrypted = sp.run(('systemd-creds', 'encrypt', f'--name={CREDENTIAL_NAME}', '-', '-'),
                       capture_output=True,
                       check=True,
                       input=json.dumps(data, sort_keys=True).encode()).stdout
    with NamedTemporaryFile(delete=False, dir=path.parent, prefix=f'.{path.name}.') as f:
        f.write(encrypted)
    Path(f.name).replace(path)


class Keyring(KeyringBackend):
    """
    Keyring that stores secrets in a systemd credential.

    Reads come from the encrypted file specified by :py:data:`FILE_ENV_VAR` when set, and otherwise
    from the credential systemd passed to the service. Writes go to the encrypted file only. A
    running service sees a write after the next restart unless it also has :py:data:`FILE_ENV_VAR`
    set.
    """
    def __init__(self) -> None:
        super().__init__()  # type: ignore[no-untyped-call]

    @properties.classproperty
    @override
    def priority(cls) -> float:  # ruff: ignore[invalid-first-argument-name-for-method]
        """
        Rank the backend above the desktop keyrings when a credential source is configured.

        Returns
        -------
        float
            The priority.

        Raises
        ------
        RuntimeError
            If the process has no credential named :py:data:`CREDENTIAL_NAME` and
            :py:data:`FILE_ENV_VAR` is unset.
        """
        if _credential_path() is None and _encrypted_path() is None:
            msg = f'No systemd credential named `{CREDENTIAL_NAME}` and `{FILE_ENV_VAR}` is unset.'
            raise RuntimeError(msg)
        return 9

    @override
    def get_password(self, service: str, username: str) -> str | None:
        """
        Get the secret stored for ``username`` under ``service``.

        Returns
        -------
        str | None
            The secret, or ``None`` if there is none.
        """
        secret = _load().get(service, {}).get(username)
        return secret if isinstance(secret, str) else None

    @override
    def set_password(self, service: str, username: str, password: str) -> None:
        """
        Store a secret in the encrypted credential file.

        Raises
        ------
        PasswordSetError
            If :py:data:`FILE_ENV_VAR` is unset or ``systemd-creds`` fails.
        """
        # ponytail: read-modify-write without a lock, so concurrent writers can lose an update.
        data = _load()
        data.setdefault(service, {})[username] = password
        try:
            _save(data)
        except sp.CalledProcessError as e:
            raise PasswordSetError(e.stderr.decode(errors='replace').strip()) from e

    @override
    def delete_password(self, service: str, username: str) -> None:
        """
        Delete a secret from the encrypted credential file.

        Raises
        ------
        PasswordDeleteError
            If the secret does not exist, :py:data:`FILE_ENV_VAR` is unset, or ``systemd-creds``
            fails.
        """
        data = _load()
        if username not in data.get(service, {}):
            msg = 'Password not found.'
            raise PasswordDeleteError(msg)
        del data[service][username]
        if not data[service]:
            del data[service]
        try:
            _save(data)
        except PasswordSetError as e:
            raise PasswordDeleteError(str(e)) from e
        except sp.CalledProcessError as e:
            raise PasswordDeleteError(e.stderr.decode(errors='replace').strip()) from e
