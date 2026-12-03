"""
Keyring backend for systemd service credentials.

A service loads a credential named ``keyring`` storing JSON shaped
``{service: {username: secret}}``, for example with
``LoadCredentialEncrypted=keyring:/etc/credstore.encrypted/my-keyring``. Setting
``KEYRING_SYSTEMD_CREDS_FILE=/etc/credstore.encrypted/my-keyring`` makes the backend read and write
that file with ``systemd-creds``; the ``file`` option in the ``[systemd_creds_keyring]`` section
of keyring's ``keyringrc.cfg`` does the same when the variable is unset. The backend is viable only
while the credential is present or an encrypted file is configured.

Select the backend by its full name, for example ``keyring -b systemd_creds_keyring.Keyring``,
``PYTHON_KEYRING_BACKEND=systemd_creds_keyring.Keyring``, or ``default-keyring`` in the
``[backend]`` section of ``keyringrc.cfg``, or pass an instance to :py:func:`keyring.set_keyring`.
"""

from __future__ import annotations

from .backend import CONFIG_SECTION, CREDENTIAL_NAME, FILE_ENV_VAR, Keyring

__all__ = ('CONFIG_SECTION', 'CREDENTIAL_NAME', 'FILE_ENV_VAR', 'Keyring')
__version__ = '0.0.1'
