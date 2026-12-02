#!/usr/bin/env python3
"""Validate the integration scaffold and prevent accidental raw asset commits."""
from __future__ import annotations

import csv
import json
from pathlib import Path, PurePosixPath
import re
import subprocess
import sys
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
STATUSES = {'awaiting_import', 'importing', 'reproducible', 'integrated', 'verified'}
ASSET_SUFFIXES = {'.pt', '.pth', '.ckpt', '.safetensors', '.onnx', '.engine', '.bin',
                  '.h5', '.hdf5', '.gguf', '.mp4', '.mov', '.avi', '.pcd', '.las',
                  '.npy', '.npz', '.parquet', '.zip', '.tar', '.tgz', '.7z'}


def relative_path(value):
    if not isinstance(value, str) or not value or '\\' in value:
        return False
    p = PurePosixPath(value)
    return not p.is_absolute() and '..' not in p.parts and ':' not in p.parts[0]


def tracked_files():
    try:
        top = subprocess.check_output(['git', '-C', str(ROOT), 'rev-parse', '--show-toplevel'], stderr=subprocess.DEVNULL, text=True).strip()
        if Path(top).resolve() == ROOT:
            output = subprocess.check_output(['git', '-C', str(ROOT), 'ls-files', '-z'])
            return [ROOT / p for p in output.decode().split('\0') if p]
    except (OSError, subprocess.CalledProcessError):
        pass
    return [p for p in ROOT.rglob('*') if p.is_file() and '.git' not in p.relative_to(ROOT).parts]


def main():
    errors = []
    required = ['README.md', 'CONTRIBUTING.md', 'SECURITY.md', '.gitignore',
                'docs/onboarding/member-upload.md', 'docs/project/module-registry.csv',
                'docs/acceptance/requirements.csv', 'contracts/schemas/model-manifest.schema.json',
                'models/manifests/example.model.json', 'tools/verify_model_files.py']
    for rel in required:
        if not (ROOT / rel).is_file():
            errors.append(f'Missing required file: {rel}')

    files = tracked_files()
    for path in files:
        rel = path.relative_to(ROOT).as_posix()
        if not path.exists():
            continue  # A deletion in the working tree is checked by the PR diff.
        if path.is_symlink():
            errors.append(f'Symlinks require explicit integration review: {rel}')
            continue
        if path.name.startswith('.env') and path.name != '.env.example':
            errors.append(f'Local environment file must not be tracked: {rel}')
        if path.suffix.lower() in {'.pem', '.key'}:
            errors.append(f'Potential private key must not be tracked: {rel}')
        if path.stat().st_size > 10 * 1024 * 1024:
            errors.append(f'File exceeds the 10 MiB source policy; use asset storage or LFS: {rel}')
        if path.suffix.lower() in ASSET_SUFFIXES or path.name.endswith('.tar.gz'):
            with path.open('rb') as stream:
                prefix = stream.read(1024)
            if not re.fullmatch(rb'version https://git-lfs.github.com/spec/v1\noid sha256:[a-f0-9]{64}\nsize [0-9]+\n', prefix):
                errors.append(f'Raw asset must use approved storage or a valid LFS pointer: {rel}')
        if path.suffix == '.json':
            try:
                json.loads(path.read_text(encoding='utf-8'))
            except (ValueError, UnicodeError) as exc:
                errors.append(f'Invalid JSON in {rel}: {exc}')

    registry = ROOT / 'docs/project/module-registry.csv'
    if registry.exists():
        with registry.open(newline='', encoding='utf-8') as stream:
            rows = list(csv.DictReader(stream))
        ids = set()
        for row in rows:
            mid, rel = row.get('module_id', ''), row.get('path', '')
            if not mid or mid in ids:
                errors.append(f'Missing or duplicate module id: {mid}')
            ids.add(mid)
            if not relative_path(rel):
                errors.append(f'Invalid module path: {rel}')
                continue
            module_dir = ROOT / rel
            for name in ['README.md', 'module.json']:
                if not (module_dir / name).is_file():
                    errors.append(f'Module {mid} missing {name}')
            descriptor = module_dir / 'module.json'
            if descriptor.is_file():
                try:
                    data = json.loads(descriptor.read_text(encoding='utf-8'))
                    if data.get('id') != mid or data.get('status') != row.get('status'):
                        errors.append(f'Module id/status disagrees with registry: {mid}')
                    if data.get('status') not in STATUSES:
                        errors.append(f'Unknown integration status: {mid}')
                    if data.get('status') in {'reproducible', 'integrated', 'verified'}:
                        if not data.get('verification') or not data.get('owner'):
                            errors.append(f'Verified module needs owner and evidence: {mid}')
                except (ValueError, AttributeError) as exc:
                    errors.append(f'Invalid descriptor for {mid}: {exc}')

    model_ids = set()
    for path in sorted((ROOT / 'models/manifests').glob('*.json')):
        rel = path.relative_to(ROOT).as_posix()
        try:
            data = json.loads(path.read_text(encoding='utf-8'))
            if not isinstance(data, dict):
                raise ValueError('manifest must be an object')
            if data.get('schema_version') != '1.0':
                errors.append(f'Unsupported model schema version: {rel}')
            for key in ['model_id', 'version']:
                if not isinstance(data.get(key), str) or not data[key].strip():
                    errors.append(f'Missing model {key}: {rel}')
            key = (str(data.get('model_id')), str(data.get('version')))
            if key in model_ids:
                errors.append(f'Duplicate model version: {key}')
            model_ids.add(key)
            status = data.get('status')
            if status not in {'draft', 'available', 'verified'}:
                errors.append(f'Unknown model status: {rel}')
            assets = data.get('files')
            if not isinstance(assets, list):
                errors.append(f'Model files must be a list: {rel}')
                continue
            if status in {'available', 'verified'}:
                for key in ['owner', 'code_revision', 'config_path']:
                    if not isinstance(data.get(key), str) or not data[key].strip():
                        errors.append(f'Available model needs {key}: {rel}')
                if not assets:
                    errors.append(f'Available model needs actual asset entries: {rel}')
            if status == 'verified' and not data.get('evaluation_reports'):
                errors.append(f'Verified model needs evaluation reports: {rel}')
            seen_paths = set()
            for asset in assets:
                if not isinstance(asset, dict):
                    errors.append(f'Asset entry must be an object: {rel}')
                    continue
                ap = asset.get('path')
                if not relative_path(ap) or ap in seen_paths:
                    errors.append(f'Unsafe or duplicate asset path in {rel}: {ap}')
                seen_paths.add(str(ap))
                size = asset.get('size_bytes')
                if type(size) is not int or size < 0:
                    errors.append(f'Invalid asset size in {rel}: {ap}')
                if not re.fullmatch('[a-f0-9]{64}', str(asset.get('sha256', ''))):
                    errors.append(f'Invalid SHA-256 in {rel}: {ap}')
                uri = asset.get('storage_uri')
                if not isinstance(uri, str) or not uri.strip():
                    errors.append(f'Missing storage URI in {rel}: {ap}')
                else:
                    parts = urlsplit(uri)
                    if parts.username or parts.password or parts.query:
                        errors.append(f'Use credential-free persistent storage references in {rel}: {ap}')
        except (ValueError, TypeError, AttributeError) as exc:
            errors.append(f'Invalid model manifest {rel}: {exc}')

    if errors:
        for error in errors:
            print(f'ERROR: {error}', file=sys.stderr)
        return 1
    print(f'Repository checks passed: {len(files)} files, {len(model_ids)} model manifests. Integration and model performance remain unverified.')
    return 0


if __name__ == '__main__':
    sys.exit(main())
