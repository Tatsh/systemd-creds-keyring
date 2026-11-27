"""Keyring backend."""

from __future__ import annotations

from pathlib import Path
import json
import os

from jaraco.classes import properties
from keyring.backend import KeyringBackend
from keyring.errors import PasswordDeleteError, PasswordSetError
from typing_extensions import override

__all__ = ('CREDENTIAL_NAME', 'Keyring')

CREDENTIAL_NAME = 'keyring'
"""Name of the credential the backend reads."""


def _credential_path() -> Path | None:
    if not (directory := os.environ.get('CREDENTIALS_DIRECTORY')):
        return None
    path = Path(directory) / CREDENTIAL_NAME
    return path if path.is_file() else None


class Keyring(KeyringBackend):
    """Keyring that reads secrets from a systemd credential and refuses to change them."""
    def __init__(self) -> None:
        super().__init__()  # type: ignore[no-untyped-call]

    @properties.classproperty
    @override
    def priority(cls) -> float:  # ruff: ignore[invalid-first-argument-name-for-method]
        """
        Rank the backend above the desktop keyrings, but only when the credential exists.

        Returns
        -------
        float
            The priority.

        Raises
        ------
        RuntimeError
            If the process has no credential named :py:data:`CREDENTIAL_NAME`.
        """
        if _credential_path() is None:
            msg = f'No systemd credential named `{CREDENTIAL_NAME}`.'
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
        if (path := _credential_path()) is None:
            return None
        secret = json.loads(path.read_text(encoding='utf-8')).get(service, {}).get(username)
        return secret if isinstance(secret, str) else None

    @override
    def set_password(self, service: str, username: str, password: str) -> None:
        """
        Refuse to store a secret, since systemd credentials are read-only.

        Raises
        ------
        PasswordSetError
            Always.
        """
        msg = 'systemd credentials are read-only.'
        raise PasswordSetError(msg)

    @override
    def delete_password(self, service: str, username: str) -> None:
        """
        Refuse to delete a secret, since systemd credentials are read-only.

        Raises
        ------
        PasswordDeleteError
            Always.
        """
        msg = 'systemd credentials are read-only.'
        raise PasswordDeleteError(msg)
