"""
Read-only keyring backend for systemd service credentials.

A service loads a credential named ``keyring`` holding JSON shaped
``{service: {username: secret}}``, for example with
``LoadCredentialEncrypted=keyring:/etc/credstore.encrypted/my-keyring``. The backend is viable only
while that credential is present, so it is chosen inside such a service and nowhere else.
"""

from __future__ import annotations

from .backend import CREDENTIAL_NAME, Keyring

__all__ = ('CREDENTIAL_NAME', 'Keyring')
__version__ = '0.0.1'
