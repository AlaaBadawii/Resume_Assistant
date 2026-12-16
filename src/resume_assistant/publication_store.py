'''Secure immutable-generation storage for publication artifacts.

Creates generation directories and artifact envelopes under the private
processed boundary using pinned no-follow directory handles, exclusive
file creation, and descriptor-relative atomic replacement. Manifest
replacement at the --output address is the sole publication commit point.
'''

import hashlib
import json
import os
import re
from pathlib import Path
from typing import Any

from resume_assistant import private_input
from resume_assistant.models import (
    CandidateEvidenceCatalog,
    DocumentSnapshot,
    SCHEMA_VERSION,
)
from resume_assistant.private_output import PrivateOutput, PrivateOutputError, normalize_output_path
from resume_assistant.publication import (
    ArtifactEntry,
    GenerationEnvelope,
    MANIFEST_FORMAT_KIND,
    PUBLICATION_FORMAT_VERSION,
    PublicationManifest,
    PublicationError,
)

EXTRACTIONS_DIR_NAME = '.extractions'
GENERATIONS_DIR_NAME = 'generations'
PRIVATE_PROCESSED_COMPONENTS = ('data', 'private', 'processed')


def _unique_json_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError('Duplicate JSON key.')
        result[key] = value
    return result


def _reject_json_constant(value):
    raise ValueError('Nonstandard JSON constant.')


def resolve_bundle_key(project_root: Path, manifest_address: Path) -> str:
    '''SHA-256 of the manifest address relative to the private processed root.'''
    root = Path(os.path.abspath(project_root))
    target = Path(os.path.abspath(manifest_address))
    try:
        relative = target.relative_to(root)
    except ValueError as error:
        raise PublicationError('Manifest address is not under the project root.') from error
    if relative.parts[:3] != PRIVATE_PROCESSED_COMPONENTS:
        raise PublicationError('Manifest address is not under data/private/processed.')
    digest_input = str(Path(*relative.parts[3:]))
    return hashlib.sha256(digest_input.encode('utf-8')).hexdigest()


def generation_store_path(project_root: Path, bundle_key: str) -> Path:
    if not re.fullmatch('[a-f0-9]{64}', bundle_key):
        raise PublicationError('Invalid bundle key.')
    return (
        Path(os.path.abspath(project_root))
        / 'data'
        / 'private'
        / 'processed'
        / EXTRACTIONS_DIR_NAME
        / bundle_key
    )


def generation_dir_path(
    project_root: Path, bundle_key: str, generation_id: str
) -> Path:
    if not re.fullmatch('[A-Za-z0-9][A-Za-z0-9_-]{0,63}', generation_id):
        raise PublicationError('Invalid generation identifier.')
    return generation_store_path(project_root, bundle_key) / GENERATIONS_DIR_NAME / generation_id


def reserve_generation(
    project_root: Path, bundle_key: str, generation_id: str
) -> tuple[Path, tuple[int, int]]:
    target = generation_dir_path(project_root, bundle_key, generation_id)
    try:
        with PrivateOutput(project_root, target) as reservation:
            return target, reservation.reserve_directory()
    except (PrivateOutputError, OSError):
        raise PublicationError('Cannot reserve a fresh private generation.') from None


def _read_envelope(path: Path) -> bytes:
    try:
        return private_input.read_local_bytes(
            path, label='Publication artifact', missing_error=private_input.PrivateInputMissingError,
        )[1]
    except private_input.PrivateInputMissingError:
        raise PublicationError('Candidate evidence artifact input file could not be found.') from None
    except private_input.PrivateInputError:
        raise PublicationError('Committed artifact missing or unsafe.') from None


def _serialize_envelope(
    *,
    generation_id: str,
    artifact_kind: str,
    payload_schema_version: str,
    payload: dict[str, Any],
) -> str:
    envelope = GenerationEnvelope(
        generation_id=generation_id,
        artifact_kind=artifact_kind,  # type: ignore[arg-type]
        payload_schema_version=payload_schema_version,
        payload=payload,
    )
    return envelope.model_dump_json(indent=2, warnings='error')


def write_artifact_envelope(
    generation_dir: Path,
    *,
    project_root: Path,
    identity: tuple[int, int],
    kind: str,
    payload_schema_version: str,
    payload: dict[str, Any],
    generation_id: str,
) -> ArtifactEntry:
    '''Write an immutable artifact envelope and return its manifest entry.

    The envelope is exclusively created, written, closed, and atomically
    replaced into the generation directory. Bytes are read back and
    checksum/length verified before returning.
    '''
    artifact_name = f'{kind}.json'
    relative_path = f'{GENERATIONS_DIR_NAME}/{generation_dir.name}/{artifact_name}'
    payload_json = _serialize_envelope(
        generation_id=generation_id,
        artifact_kind=kind,
        payload_schema_version=payload_schema_version,
        payload=payload,
    )
    payload_bytes = payload_json.encode('utf-8')
    sha256 = hashlib.sha256(payload_bytes).hexdigest()
    byte_length = len(payload_bytes)

    path = generation_dir / artifact_name
    with PrivateOutput(project_root, path, create_parents=False) as target:
        if target.parent_identity() != identity:
            raise PublicationError('Reserved generation changed.')
        target.write_json(payload_json)
        written = _read_envelope(path)
        target.ensure_current()
    if written != payload_bytes:
        raise PublicationError('Artifact envelope write verification failed.')
    if hashlib.sha256(written).hexdigest() != sha256:
        raise PublicationError('Artifact envelope checksum verification failed.')

    return ArtifactEntry(
        kind=kind,  # type: ignore[arg-type]
        payload_schema_version=payload_schema_version,
        relative_path=relative_path,
        sha256=sha256,
        byte_length=byte_length,
    )


def read_manifest(project_root: Path, manifest_address: Path) -> PublicationManifest:
    '''Read and validate a publication manifest from the --output address.'''
    manifest_path = normalize_output_path(project_root, manifest_address)
    text = private_input.read_artifact_text(manifest_path, artifact='candidate_evidence')
    try:
        document = json.loads(
            text,
            object_pairs_hook=_unique_json_object,
            parse_constant=_reject_json_constant,
        )
    except (ValueError, RecursionError) as error:
        raise PublicationError('Manifest must contain valid, unambiguous JSON.') from error
    if not isinstance(document, dict):
        raise PublicationError('Manifest must be a JSON object.')
    if document.get('format') != MANIFEST_FORMAT_KIND:
        raise PublicationError('Input is not a publication manifest.')
    return PublicationManifest.model_validate(document, strict=True)


def read_generation_artifacts(
    project_root: Path,
    bundle_key: str,
    generation_id: str,
    manifest: PublicationManifest,
) -> tuple[DocumentSnapshot, CandidateEvidenceCatalog]:
    '''Load and verify the mandatory snapshot/catalog pair of a committed generation.

    Both artifacts are mandatory. A missing snapshot or catalog rejects the
    managed generation; publication failure before the manifest commit leaves
    no committed generation to read, so there is no optional snapshot path.
    '''
    if (manifest.format_version != PUBLICATION_FORMAT_VERSION
            or manifest.generation_id != generation_id or manifest.bundle_key != bundle_key):
        raise PublicationError('Manifest version or generation binding is invalid.')
    for kind, entry in (('snapshot', manifest.snapshot), ('catalog', manifest.catalog)):
        if entry.kind != kind or entry.payload_schema_version != SCHEMA_VERSION:
            raise PublicationError('Manifest artifact kind or schema version is invalid.')
    gen_dir = generation_dir_path(project_root, bundle_key, generation_id)
    snapshot_path = gen_dir / 'snapshot.json'
    catalog_path = gen_dir / 'catalog.json'

    catalog_bytes = _read_envelope(catalog_path)
    catalog_entry = manifest.catalog

    if len(catalog_bytes) != catalog_entry.byte_length:
        raise PublicationError('Catalog byte length disagrees with manifest.')
    if hashlib.sha256(catalog_bytes).hexdigest() != catalog_entry.sha256:
        raise PublicationError('Catalog checksum disagrees with manifest.')

    catalog_envelope = GenerationEnvelope.model_validate_json(
        catalog_bytes, strict=True
    )

    if catalog_envelope.generation_id != generation_id:
        raise PublicationError('Catalog envelope generation ID disagrees with manifest.')
    if catalog_envelope.artifact_kind != 'catalog':
        raise PublicationError('Catalog envelope artifact kind disagrees with manifest.')
    if catalog_envelope.payload_schema_version != SCHEMA_VERSION:
        raise PublicationError('Catalog payload schema version is not supported.')

    catalog = CandidateEvidenceCatalog.model_validate_json(
        json.dumps(catalog_envelope.payload), strict=True
    )

    snapshot_bytes = _read_envelope(snapshot_path)
    snapshot_entry = manifest.snapshot

    if len(snapshot_bytes) != snapshot_entry.byte_length:
        raise PublicationError('Snapshot byte length disagrees with manifest.')
    if hashlib.sha256(snapshot_bytes).hexdigest() != snapshot_entry.sha256:
        raise PublicationError('Snapshot checksum disagrees with manifest.')

    snapshot_envelope = GenerationEnvelope.model_validate_json(
        snapshot_bytes, strict=True
    )
    if snapshot_envelope.format_version != PUBLICATION_FORMAT_VERSION:
        raise PublicationError('Snapshot envelope format version is not supported.')
    if snapshot_envelope.generation_id != generation_id:
        raise PublicationError('Snapshot envelope generation ID disagrees with manifest.')
    if snapshot_envelope.artifact_kind != 'snapshot':
        raise PublicationError('Snapshot envelope artifact kind disagrees with manifest.')
    if snapshot_envelope.payload_schema_version != SCHEMA_VERSION:
        raise PublicationError('Snapshot payload schema version is not supported.')

    snapshot = DocumentSnapshot.model_validate_json(
        json.dumps(snapshot_envelope.payload), strict=True
    )

    if manifest.catalog.relative_path != f'generations/{generation_id}/catalog.json':
        raise PublicationError('Manifest catalog path disagrees with committed generation.')
    if manifest.snapshot.relative_path != f'generations/{generation_id}/snapshot.json':
        raise PublicationError('Manifest snapshot path disagrees with committed generation.')

    if (manifest.source_sha256 != snapshot.source_sha256
            or manifest.source_filename != snapshot.source_filename):
        raise PublicationError('Manifest source metadata disagrees with snapshot.')
    return snapshot, catalog
