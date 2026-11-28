"""Exercise output-directory checksums through the real EOS and CVP commands."""

import hashlib
from pathlib import Path
from unittest.mock import Mock
import xml.etree.ElementTree as ET

import pytest
from typer.testing import CliRunner

from eos_downloader.cli.cli import app
from eos_downloader.logics.arista_server import AristaServer


@pytest.mark.parametrize("product", ["eos", "cvp"])
@pytest.mark.parametrize("valid", [True, False], ids=["valid", "corrupt"])
def test_real_manager_verifies_output_cache(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, product: str, valid: bool
) -> None:
    """Real catalogue roles reach verification and preserve mismatch exit 1."""
    monkeypatch.chdir(tmp_path)
    output = Path("nested output")
    output.mkdir()
    content = b"small cached package"
    is_eos = product == "eos"
    version = "4.36.2F" if is_eos else "2026.1.0"
    filename = f"cEOS-lab-{version}.tar.xz" if is_eos else f"cvp-upgrade-{version}.tgz"
    checksum_name = f"{filename}.{'sha512sum' if is_eos else 'md5'}"
    digest = hashlib.new("sha512" if is_eos else "md5", content).hexdigest()
    (output / filename).write_bytes(content if valid else b"corrupt package")
    (output / checksum_name).write_text(f"{digest}  {filename}\n", encoding="utf-8")
    catalogue = ET.ElementTree(
        ET.fromstring(
            f'<cvpFolderList><file path="/image">{filename}</file>'
            f'<file path="/checksum">{checksum_name}</file></cvpFolderList>'
        )
    )
    monkeypatch.setattr(AristaServer, "authenticate", lambda self: True)
    monkeypatch.setattr(AristaServer, "get_xml_data", lambda self: catalogue)
    monkeypatch.setattr(
        AristaServer, "get_url", lambda self, path: f"https://example.test{path}"
    )
    monkeypatch.setattr("eos_downloader.cli.cli.get_default_map", lambda: None)
    transport = Mock()
    monkeypatch.setattr(
        "eos_downloader.logics.download.download_files_concurrently", transport
    )

    result = CliRunner().invoke(
        app,
        [
            "--token",
            "test-token",
            "get",
            product,
            "--version",
            version,
            "--format",
            "cEOS" if is_eos else "upgrade",
            "--output",
            str(output),
            "--no-progress",
        ],
    )

    assert result.exit_code == (0 if valid else 1), result.output
    assert ("found in cache" if valid else "Incorrect checksum") in result.output
    transport.assert_not_called()
