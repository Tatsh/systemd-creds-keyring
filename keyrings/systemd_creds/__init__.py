"""
Keyring backend for systemd service credentials.

A service loads a credential named ``keyring`` storing JSON shaped
``{service: {username: secret}}``, for example with
``LoadCredentialEncrypted=keyring:/etc/credstore.encrypted/my-keyring``. Setting
``KEYRING_SYSTEMD_CREDS_FILE=/etc/credstore.encrypted/my-keyring`` makes the backend read and write
that file with ``systemd-creds``. The backend is viable only while the credential is present or
the variable is set.
"""

from __future__ import annotations

from .backend import CREDENTIAL_NAME, FILE_ENV_VAR, Keyring

__all__ = ('CREDENTIAL_NAME', 'FILE_ENV_VAR', 'Keyring')
__version__ = '0.0.1'
