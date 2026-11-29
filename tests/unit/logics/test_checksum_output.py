"""Regression coverage for issue #251 using real files and checksum operations."""

import hashlib
from pathlib import Path
from unittest.mock import Mock

import pytest

from eos_downloader.logics.arista_xml_server import (
    AristaXmlObjects,
    CvpXmlObject,
    EosXmlObject,
)
from eos_downloader.logics.download import SoftManager


@pytest.fixture(
    params=["sha512sum", "md5sum", "md5"],
    ids=["eos-sha512", "cvp-md5sum", "cvp-md5-alias"],
)
def package(
    request: pytest.FixtureRequest,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> tuple[AristaXmlObjects, str, dict[str, bytes]]:
    """Use real catalogue roles/filenames with a small matching package."""
    check_type = request.param
    is_eos = check_type == "sha512sum"
    filename = "cEOS-lab-4.36.2F.tar.xz" if is_eos else "cvp-upgrade-2026.1.0.tgz"
    checksum_name = f"{filename}.{'sha512sum' if is_eos else 'md5'}"
    content = b"package bytes for output-directory checksum verification"
    digest = hashlib.new("sha512" if is_eos else "md5", content).hexdigest()
    payloads = {
        filename: content,
        checksum_name: f"{digest}  {filename}\n".encode(),
    }
    catalogue = tmp_path / "catalogue.xml"
    catalogue.write_text(
        "<cvpFolderList>"
        + "".join(f'<file path="/{name}">{name}</file>' for name in payloads)
        + "</cvpFolderList>",
        encoding="utf-8",
    )
    image_class = EosXmlObject if is_eos else CvpXmlObject
    image = image_class(
        searched_version="4.36.2F" if is_eos else "2026.1.0",
        image_type="cEOS" if is_eos else "upgrade",
        xml_path=str(catalogue),
    )
    monkeypatch.setattr(
        image.server, "get_url", lambda path: f"https://example.test{path}"
    )
    return image, check_type, payloads


@pytest.fixture(params=["relative", "absolute", "default"])
def output_directory(
    request: pytest.FixtureRequest,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> str:
    """Run from a directory distinct from non-default output destinations."""
    working_directory = tmp_path / "working"
    working_directory.mkdir()
    monkeypatch.chdir(working_directory)
    if request.param == "relative":
        return "eos/4.36/"
    if request.param == "absolute":
        return str(tmp_path / "image store" / "nested")
    return "."


@pytest.fixture
def transport(
    package: tuple[AristaXmlObjects, str, dict[str, bytes]],
    monkeypatch: pytest.MonkeyPatch,
) -> Mock:
    """Replace only transport; retain real download bookkeeping and hashing."""
    _image, _check_type, payloads = package

    def transfer(items: list[tuple[str, str, str]], _reporter: object) -> None:
        for _url, destination, filename in items:
            path = Path(destination)
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(payloads[filename])

    mock_transport = Mock(side_effect=transfer)
    monkeypatch.setattr(
        "eos_downloader.logics.download.download_files_concurrently", mock_transport
    )
    return mock_transport


@pytest.mark.parametrize("cache_state", ["empty", "both", "image", "checksum", "force"])
def test_downloads_then_checksum_uses_output_directory(
    package: tuple[AristaXmlObjects, str, dict[str, bytes]],
    output_directory: str,
    transport: Mock,
    cache_state: str,
) -> None:
    """Verify downloads, full/partial cache, and force across output path forms."""
    image, check_type, payloads = package
    output = Path(output_directory)
    output.mkdir(parents=True, exist_ok=True)
    cached = set()
    for filename, content in payloads.items():
        role = "image" if filename == image.filename else "checksum"
        if cache_state in ("both", "force", role):
            (output / filename).write_bytes(
                b"stale cache" if cache_state == "force" else content
            )
            cached.add(filename)

    manager = SoftManager(force_download=cache_state == "force")
    result = manager.downloads(image, output_directory, progress="none")

    assert manager.checksum(check_type) is True
    assert result == (output_directory, cache_state == "both")
    expected_transfers = (
        set(payloads) if cache_state == "force" else set(payloads) - cached
    )
    if expected_transfers:
        transport.assert_called_once()
        assert {item[2] for item in transport.call_args.args[0]} == expected_transfers
    else:
        transport.assert_not_called()
    assert {
        filename: (output / filename).read_bytes() for filename in payloads
    } == payloads


def test_corrupt_output_cache_is_rejected_despite_valid_working_directory_files(
    package: tuple[AristaXmlObjects, str, dict[str, bytes]],
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    transport: Mock,
) -> None:
    """Never validate an unrelated working-directory pair instead of the output."""
    image, check_type, payloads = package
    monkeypatch.chdir(tmp_path)
    output = Path("eos/4.36")
    output.mkdir(parents=True)
    for filename, content in payloads.items():
        Path(filename).write_bytes(content)
        (output / filename).write_bytes(content)
    (output / image.filename).write_bytes(b"corrupt cached package")

    manager = SoftManager()
    assert manager.downloads(image, str(output), progress="none") == (str(output), True)
    with pytest.raises(ValueError, match="Incorrect checksum"):
        manager.checksum(check_type)

    transport.assert_not_called()
    assert (output / image.filename).read_bytes() == b"corrupt cached package"
    assert (output / image.hash_filename()).read_bytes() == payloads[
        image.hash_filename()
    ]


def test_dry_run_does_not_require_output_files(
    package: tuple[AristaXmlObjects, str, dict[str, bytes]],
    output_directory: str,
    transport: Mock,
) -> None:
    """Keep dry-run usable with an empty output directory and no file writes."""
    image, check_type, payloads = package
    manager = SoftManager(dry_run=True)

    assert manager.downloads(image, output_directory, progress="none") == (
        output_directory,
        False,
    )
    assert manager.checksum(check_type) is True

    transport.assert_not_called()
    assert all(
        not (Path(output_directory) / filename).exists() for filename in payloads
    )


@pytest.mark.parametrize("missing", ["image", "checksum"])
def test_genuinely_missing_files_preserve_file_not_found(
    package: tuple[AristaXmlObjects, str, dict[str, bytes]],
    output_directory: str,
    transport: Mock,
    missing: str,
) -> None:
    """Missing output files must not fall back to unrelated working files."""
    image, check_type, payloads = package
    manager = SoftManager()
    manager.downloads(image, output_directory, progress="none")
    filename = image.filename if missing == "image" else image.hash_filename()
    missing_path = Path(output_directory) / filename
    missing_path.unlink()
    if output_directory != ".":
        Path(filename).write_bytes(payloads[filename])

    with pytest.raises(FileNotFoundError) as exc_info:
        manager.checksum(check_type)

    assert Path(exc_info.value.filename) == missing_path
    transport.assert_called_once()
