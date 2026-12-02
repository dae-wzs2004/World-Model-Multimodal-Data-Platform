#!/usr/bin/env python3
"""Verify local model files by size and SHA-256 without loading the model."""
import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
import sys


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('manifest', type=Path)
    parser.add_argument('--root', required=True, type=Path, help='Local asset root; manifest paths are relative to it')
    args = parser.parse_args()
    root = args.root.resolve()
    try:
        data = json.loads(args.manifest.read_text(encoding='utf-8'))
        files = data.get('files')
        if not isinstance(files, list) or not files:
            raise ValueError('Manifest has no asset entries; a draft example cannot be verified')
        errors = []
        seen = set()
        for entry in files:
            if not isinstance(entry, dict):
                raise ValueError('Asset entries must be objects')
            name = entry.get('path')
            if not isinstance(name, str) or not name or '\\' in name:
                raise ValueError('Asset path must be a relative POSIX path')
            p = PurePosixPath(name)
            if p.is_absolute() or '..' in p.parts or ':' in p.parts[0] or name in seen:
                raise ValueError(f'Unsafe or duplicate asset path: {name}')
            seen.add(name)
            path = (root / name).resolve()
            if not path.is_relative_to(root):
                raise ValueError(f'Asset path escapes root: {name}')
            expected_size, expected_hash = entry.get('size_bytes'), entry.get('sha256')
            if type(expected_size) is not int or expected_size < 0 or not re.fullmatch('[a-f0-9]{64}', str(expected_hash)):
                raise ValueError(f'Invalid size or SHA-256: {name}')
            if not path.is_file():
                errors.append(f'Missing file: {name}')
                continue
            if path.stat().st_size != expected_size:
                errors.append(f'Size mismatch: {name}')
                continue
            digest = hashlib.sha256()
            with path.open('rb') as stream:
                for chunk in iter(lambda: stream.read(8 * 1024 * 1024), b''):
                    digest.update(chunk)
            if digest.hexdigest() != expected_hash:
                errors.append(f'SHA-256 mismatch: {name}')
            else:
                print(f'OK: {name}')
        if errors:
            for error in errors:
                print(f'ERROR: {error}', file=sys.stderr)
            return 1
        print(f'All {len(files)} model files verified. This check does not validate model quality.')
        return 0
    except (OSError, ValueError, TypeError, AttributeError) as exc:
        print(f'ERROR: {exc}', file=sys.stderr)
        return 1


if __name__ == '__main__':
    sys.exit(main())
