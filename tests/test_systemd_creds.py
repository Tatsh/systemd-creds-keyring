from __future__ import annotations

from importlib.metadata import entry_points
from typing import TYPE_CHECKING

from keyring.errors import PasswordDeleteError, PasswordSetError
import pytest

from keyrings.systemd_creds import Keyring

if TYPE_CHECKING:
    from pathlib import Path


@pytest.mark.usefixtures('credentials_directory')
@pytest.mark.parametrize(
    ('service', 'username', 'expected'),
    [
        ('svc', 'user', 'secret'),
        ('deltona:mpr:google', 'a@b.c', '{}'),
        ('svc', 'missing', None),
        ('missing', 'user', None),
        ('svc', 'number', None),
    ],
)
def test_get_password(service: str, username: str, expected: str | None) -> None:
    assert Keyring().get_password(service, username) == expected


@pytest.mark.usefixtures('credentials_directory')
def test_priority_with_credential() -> None:
    assert Keyring.priority == 9


def test_priority_without_directory(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv('CREDENTIALS_DIRECTORY', raising=False)
    with pytest.raises(RuntimeError, match='No systemd credential'):
        _ = Keyring.priority


def test_priority_without_credential(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv('CREDENTIALS_DIRECTORY', str(tmp_path))
    with pytest.raises(RuntimeError, match='No systemd credential'):
        _ = Keyring.priority


def test_get_password_without_directory(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv('CREDENTIALS_DIRECTORY', raising=False)
    assert Keyring().get_password('svc', 'user') is None


def test_set_password_refused() -> None:
    with pytest.raises(PasswordSetError):
        Keyring().set_password('svc', 'user', 'new')


def test_delete_password_refused() -> None:
    with pytest.raises(PasswordDeleteError):
        Keyring().delete_password('svc', 'user')


def test_entry_point_registered() -> None:
    (ep,) = entry_points(group='keyring.backends', name='systemd-creds')
    assert ep.value == 'keyrings.systemd_creds'
