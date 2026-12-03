"""Configuration for Pytest."""

from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING, Any, NoReturn
import os
import subprocess as sp

import pytest

if TYPE_CHECKING:
    from collections.abc import Sequence

    from pytest_mock import MockerFixture

if os.getenv('_PYTEST_RAISE', '0') != '0':  # pragma no cover

    @pytest.hookimpl(tryfirst=True)
    def pytest_exception_interact(call: pytest.CallInfo[None]) -> NoReturn:
        assert call.excinfo is not None
        raise call.excinfo.value

    @pytest.hookimpl(tryfirst=True)
    def pytest_internalerror(excinfo: pytest.ExceptionInfo[BaseException]) -> NoReturn:
        raise excinfo.value


@pytest.fixture(autouse=True)
def recover_stale_process_cwd(request: pytest.FixtureRequest) -> None:
    """
    Recover when the process cwd was removed mid-session.

    Gentoo Portage test phases often run pytest with aggressive temporary-directory retention.
    The process working directory can then point at a path that no longer exists, so
    ``Path.cwd()`` raises ``FileNotFoundError`` before ``monkeypatch.chdir`` can save the
    prior cwd.
    """
    try:
        Path.cwd()
    except FileNotFoundError:
        os.chdir(Path(request.config.rootpath))


@pytest.fixture(autouse=True)
def keyring_config_root(tmp_path_factory: pytest.TempPathFactory,
                        monkeypatch: pytest.MonkeyPatch) -> Path:
    """Empty keyring config root, so the user's ``keyringrc.cfg`` never affects a test."""
    config_home = tmp_path_factory.mktemp('config')
    monkeypatch.setenv('XDG_CONFIG_HOME', str(config_home))
    (root := config_home / 'python_keyring').mkdir()
    return root


@pytest.fixture
def credentials_directory(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """Credentials directory holding a ``keyring`` credential, as systemd would provide it."""
    (tmp_path / 'keyring').write_text(
        '{"svc": {"user": "secret", "number": 1}, "deltona:mpr:google": {"a@b.c": "{}"}}',
        encoding='utf-8',
    )
    monkeypatch.setenv('CREDENTIALS_DIRECTORY', str(tmp_path))
    return tmp_path


@pytest.fixture
def encrypted_file(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, mocker: MockerFixture) -> Path:
    """Encrypted credential file with a fake ``systemd-creds`` that stores plaintext."""
    path = tmp_path / 'credstore' / 'my-keyring'
    path.parent.mkdir()
    path.write_text('{"svc": {"user": "secret"}}', encoding='utf-8')
    monkeypatch.setenv('KEYRING_SYSTEMD_CREDS_FILE', str(path))

    def run(args: Sequence[str], **kwargs: Any) -> sp.CompletedProcess[Any]:
        if args[1] == 'decrypt':
            return sp.CompletedProcess(args, 0, Path(args[3]).read_text(encoding='utf-8'), '')
        return sp.CompletedProcess(args, 0, kwargs['input'], b'')

    mocker.patch('subprocess.run', side_effect=run)
    return path
