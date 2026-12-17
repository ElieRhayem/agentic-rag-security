
import hashlib
import json

import pytest

from app.rag import model_integrity


def prepare_test_model(tmp_path, monkeypatch):
    """Create an isolated synthetic model cache."""

    revision = model_integrity.MODEL_REVISION

    model_dir = (
        tmp_path
        / "models--test-model"
        / "snapshots"
        / revision
    )

    model_dir.mkdir(parents=True)

    trusted_content = b"trusted synthetic model content"

    model_file = model_dir / "config.json"
    model_file.write_bytes(trusted_content)

    manifest = {
        "format_version": 1,
        "model_id": model_integrity.MODEL_ID,
        "revision": revision,
        "verification_method": "sha256",
        "files": {
            "config.json": {
                "size": len(trusted_content),
                "sha256": hashlib.sha256(
                    trusted_content
                ).hexdigest(),
            }
        },
    }

    manifest_path = tmp_path / "manifest.json"

    manifest_path.write_text(
        json.dumps(manifest),
        encoding="utf-8",
    )

    monkeypatch.setattr(
        model_integrity,
        "MANIFEST_PATH",
        manifest_path,
    )

    monkeypatch.setattr(
        model_integrity,
        "snapshot_download",
        lambda **kwargs: str(model_dir),
    )

    return model_dir, model_file, manifest


def test_valid_model_integrity_passes(
    tmp_path,
    monkeypatch,
):
    model_dir, _, _ = prepare_test_model(
        tmp_path,
        monkeypatch,
    )

    result = model_integrity.verify_model_integrity()

    assert result == model_dir.resolve()

    print("MODEL_INTEGRITY_VALID_MODEL: PASS")


def test_modified_model_file_is_rejected(
    tmp_path,
    monkeypatch,
):
    _, model_file, _ = prepare_test_model(
        tmp_path,
        monkeypatch,
    )

    model_file.write_bytes(b"tampered model content")

    with pytest.raises(
        model_integrity.ModelIntegrityError
    ):
        model_integrity.verify_model_integrity()

    print("MODEL_INTEGRITY_TAMPERING: PASS")


def test_missing_model_file_is_rejected(
    tmp_path,
    monkeypatch,
):
    _, model_file, _ = prepare_test_model(
        tmp_path,
        monkeypatch,
    )

    model_file.unlink()

    with pytest.raises(
        model_integrity.ModelIntegrityError
    ):
        model_integrity.verify_model_integrity()

    print("MODEL_INTEGRITY_MISSING_FILE: PASS")


def test_incorrect_file_size_is_rejected(
    tmp_path,
    monkeypatch,
):
    _, _, manifest = prepare_test_model(
        tmp_path,
        monkeypatch,
    )

    manifest["files"]["config.json"]["size"] += 10

    model_integrity.MANIFEST_PATH.write_text(
        json.dumps(manifest),
        encoding="utf-8",
    )

    with pytest.raises(
        model_integrity.ModelIntegrityError
    ):
        model_integrity.verify_model_integrity()

    print("MODEL_INTEGRITY_FILE_SIZE: PASS")


def test_incorrect_sha256_is_rejected(
    tmp_path,
    monkeypatch,
):
    _, _, manifest = prepare_test_model(
        tmp_path,
        monkeypatch,
    )

    manifest["files"]["config.json"]["sha256"] = (
        "0" * 64
    )

    model_integrity.MANIFEST_PATH.write_text(
        json.dumps(manifest),
        encoding="utf-8",
    )

    with pytest.raises(
        model_integrity.ModelIntegrityError
    ):
        model_integrity.verify_model_integrity()

    print("MODEL_INTEGRITY_SHA256: PASS")


def test_invalid_manifest_is_rejected(
    tmp_path,
    monkeypatch,
):
    prepare_test_model(tmp_path, monkeypatch)

    model_integrity.MANIFEST_PATH.write_text(
        "{invalid json",
        encoding="utf-8",
    )

    with pytest.raises(
        model_integrity.ModelIntegrityError
    ):
        model_integrity.verify_model_integrity()

    print("MODEL_INTEGRITY_INVALID_MANIFEST: PASS")


def test_path_traversal_is_rejected(
    tmp_path,
    monkeypatch,
):
    _, _, manifest = prepare_test_model(
        tmp_path,
        monkeypatch,
    )

    manifest["files"] = {
        "../outside.txt": {
            "size": 10,
            "sha256": "0" * 64,
        }
    }

    model_integrity.MANIFEST_PATH.write_text(
        json.dumps(manifest),
        encoding="utf-8",
    )

    with pytest.raises(
        model_integrity.ModelIntegrityError
    ):
        model_integrity.verify_model_integrity()

    print("MODEL_INTEGRITY_PATH_TRAVERSAL: PASS")


def test_missing_manifest_is_rejected(
    tmp_path,
    monkeypatch,
):
    prepare_test_model(tmp_path, monkeypatch)

    model_integrity.MANIFEST_PATH.unlink()

    with pytest.raises(
        model_integrity.ModelIntegrityError
    ):
        model_integrity.verify_model_integrity()

    print("MODEL_INTEGRITY_MISSING_MANIFEST: PASS")
