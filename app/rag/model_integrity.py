
import hashlib
import json
import re
from pathlib import Path

from huggingface_hub import snapshot_download

MODEL_ID = "sentence-transformers/all-MiniLM-L6-v2"

MODEL_REVISION = (
    "1110a243fdf4706b3f48f1d95db1a4f5529b4d41"
)

MANIFEST_PATH = Path(__file__).with_name(
    "model_integrity_manifest.json"
)


class ModelIntegrityError(RuntimeError):
    """Raised when model integrity verification fails."""


def _calculate_sha256(path: Path) -> str:

    digest = hashlib.sha256()

    with path.open("rb") as file:

        for chunk in iter(
            lambda: file.read(1024 * 1024),
            b"",
        ):
            digest.update(chunk)

    return digest.hexdigest()


def verify_model_integrity() -> Path:
    """
    Verify the pinned local embedding model before loading.

    Model downloads are disabled. The application must use
    the previously cached, pinned model revision.
    """

    if not MANIFEST_PATH.is_file():
        raise ModelIntegrityError(
            "Model integrity manifest is missing."
        )

    try:
        manifest = json.loads(
            MANIFEST_PATH.read_text(encoding="utf-8")
        )
    except (OSError, ValueError) as exc:
        raise ModelIntegrityError(
            "Model integrity manifest is invalid."
        ) from exc

    if not isinstance(manifest, dict):
        raise ModelIntegrityError(
            "Invalid model integrity manifest structure."
        )

    if manifest.get("format_version") != 1:
        raise ModelIntegrityError(
            "Unsupported model manifest version."
        )

    if manifest.get("model_id") != MODEL_ID:
        raise ModelIntegrityError(
            "Unexpected embedding model identifier."
        )

    if manifest.get("revision") != MODEL_REVISION:
        raise ModelIntegrityError(
            "Unexpected embedding model revision."
        )

    if manifest.get("verification_method") != "sha256":
        raise ModelIntegrityError(
            "Unsupported integrity verification method."
        )

    files = manifest.get("files")

    if not isinstance(files, dict) or not files:
        raise ModelIntegrityError(
            "Model integrity file list is invalid."
        )

    try:
        model_path = Path(
            snapshot_download(
                repo_id=MODEL_ID,
                revision=MODEL_REVISION,
                local_files_only=True,
            )
        )
    except (OSError, ValueError) as exc:
        raise ModelIntegrityError(
            "Pinned local embedding model is unavailable."
        ) from exc

    model_root = model_path.resolve()

    # Hugging Face snapshots may link to files stored
    # in the repository's sibling blobs directory.
    cache_root = model_root.parent.parent.resolve()
    for relative_name, expected in files.items():

        if not isinstance(relative_name, str):
            raise ModelIntegrityError(
                "Invalid model manifest file path."
            )

        relative_path = Path(relative_name)

        if (
            relative_path.is_absolute()
            or ".." in relative_path.parts
        ):
            raise ModelIntegrityError(
                "Unsafe model manifest file path."
            )

        if not isinstance(expected, dict):
            raise ModelIntegrityError(
                "Invalid model file metadata."
            )

        expected_size = expected.get("size")
        expected_hash = expected.get("sha256")

        if (
            type(expected_size) is not int
            or expected_size < 0
            or not isinstance(expected_hash, str)
            or not re.fullmatch(
                r"[0-9a-f]{64}",
                expected_hash,
            )
        ):
            raise ModelIntegrityError(
                "Invalid model integrity metadata."
            )

        candidate_path = model_root / relative_path
        
        # Resolve snapshot symlinks while keeping the original
        # manifest path restricted to the snapshot directory.
        if not candidate_path.is_relative_to(model_root):
            raise ModelIntegrityError(
                "Model file escapes the model directory."
            )
        
        try:
            file_path = candidate_path.resolve(strict=True)
        except (OSError, RuntimeError) as exc:
            raise ModelIntegrityError(
                f"Model file cannot be resolved: {relative_name}"
            ) from exc
        
        # Allow Hugging Face's blobs directory, but never
        # allow resolved files outside this model's cache.
        if not file_path.is_relative_to(cache_root):
            raise ModelIntegrityError(
                f"Model file escapes the trusted cache: {relative_name}"
            )
        
        if not file_path.is_file():
            raise ModelIntegrityError(
                f"Model file is missing: {relative_name}"
            )

        if file_path.stat().st_size != expected_size:
            raise ModelIntegrityError(
                f"Model file size mismatch: {relative_name}"
            )

        actual_hash = _calculate_sha256(file_path)

        if actual_hash != expected_hash:
            raise ModelIntegrityError(
                f"Model file checksum mismatch: {relative_name}"
            )

    return model_root
