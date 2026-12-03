from __future__ import annotations

from importlib.metadata import entry_points
from typing import TYPE_CHECKING
import json
import subprocess as sp

from keyring.errors import PasswordDeleteError, PasswordSetError
import pytest

from systemd_creds_keyring import Keyring

if TYPE_CHECKING:
    from pathlib import Path

    from pytest_mock import MockerFixture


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


def test_set_password_without_file(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv('KEYRING_SYSTEMD_CREDS_FILE', raising=False)
    with pytest.raises(PasswordSetError, match='KEYRING_SYSTEMD_CREDS_FILE'):
        Keyring().set_password('svc', 'user', 'new')


@pytest.mark.usefixtures('credentials_directory')
def test_delete_password_without_file(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv('KEYRING_SYSTEMD_CREDS_FILE', raising=False)
    with pytest.raises(PasswordDeleteError, match='KEYRING_SYSTEMD_CREDS_FILE'):
        Keyring().delete_password('svc', 'user')


def test_priority_with_file_only(encrypted_file: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv('CREDENTIALS_DIRECTORY', raising=False)
    assert Keyring.priority == 9


@pytest.mark.usefixtures('credentials_directory')
def test_file_takes_precedence(encrypted_file: Path) -> None:
    assert Keyring().get_password('deltona:mpr:google', 'a@b.c') is None
    assert Keyring().get_password('svc', 'user') == 'secret'


def test_set_and_delete_round_trip(encrypted_file: Path) -> None:
    keyring = Keyring()
    keyring.set_password('svc', 'user', 'new')
    keyring.set_password('other', 'me', 'x')
    assert keyring.get_password('svc', 'user') == 'new'
    assert keyring.get_password('other', 'me') == 'x'
    keyring.delete_password('other', 'me')
    assert json.loads(encrypted_file.read_text(encoding='utf-8')) == {'svc': {'user': 'new'}}
    assert not list(encrypted_file.parent.glob('.my-keyring.*'))


def test_set_password_creates_file(encrypted_file: Path) -> None:
    encrypted_file.unlink()
    Keyring().set_password('svc', 'user', 'new')
    assert json.loads(encrypted_file.read_text(encoding='utf-8')) == {'svc': {'user': 'new'}}


def test_config_file_used_without_env_var(encrypted_file: Path, keyring_config_root: Path,
                                          monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv('KEYRING_SYSTEMD_CREDS_FILE')
    monkeypatch.delenv('CREDENTIALS_DIRECTORY', raising=False)
    (keyring_config_root / 'keyringrc.cfg').write_text(
        f'[systemd_creds_keyring]\nfile = {encrypted_file}\n', encoding='utf-8')
    assert Keyring.priority == 9
    keyring = Keyring()
    assert keyring.get_password('svc', 'user') == 'secret'
    keyring.set_password('svc', 'other', 'new')
    assert json.loads(encrypted_file.read_text(encoding='utf-8')) == {
        'svc': {
            'other': 'new',
            'user': 'secret'
        }
    }


def test_env_var_overrides_config_file(encrypted_file: Path, keyring_config_root: Path) -> None:
    (keyring_config_root / 'keyringrc.cfg').write_text(
        f'[systemd_creds_keyring]\nfile = {encrypted_file.parent / "missing"}\n', encoding='utf-8')
    assert Keyring().get_password('svc', 'user') == 'secret'


def test_config_file_without_section(keyring_config_root: Path,
                                     monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv('KEYRING_SYSTEMD_CREDS_FILE', raising=False)
    monkeypatch.delenv('CREDENTIALS_DIRECTORY', raising=False)
    (keyring_config_root / 'keyringrc.cfg').write_text(
        '[backend]\ndefault-keyring = systemd_creds_keyring.Keyring\n', encoding='utf-8')
    with pytest.raises(RuntimeError, match='No systemd credential'):
        _ = Keyring.priority


@pytest.mark.usefixtures('encrypted_file')
def test_delete_password_missing() -> None:
    with pytest.raises(PasswordDeleteError, match='not found'):
        Keyring().delete_password('svc', 'missing')


@pytest.mark.parametrize(('method', 'args', 'error'), [
    ('set_password', ('svc', 'user', 'new'), PasswordSetError),
    ('delete_password', ('svc', 'user'), PasswordDeleteError),
])
def test_encrypt_failure_preserves_file(encrypted_file: Path, mocker: MockerFixture, method: str,
                                        args: tuple[str, ...], error: type[Exception]) -> None:
    mocker.patch('subprocess.run',
                 side_effect=[
                     sp.CompletedProcess((), 0, encrypted_file.read_text(encoding='utf-8'), ''),
                     sp.CalledProcessError(1, (), stderr=b'No TPM2 device.\n'),
                 ])
    with pytest.raises(error, match=r'^No TPM2 device\.$'):
        getattr(Keyring(), method)(*args)
    assert json.loads(encrypted_file.read_text(encoding='utf-8')) == {'svc': {'user': 'secret'}}


def test_entry_point_registered() -> None:
    (ep,) = entry_points(group='keyring.backends', name='systemd-creds')
    assert ep.value == 'systemd_creds_keyring'
