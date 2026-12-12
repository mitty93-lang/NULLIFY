#!/usr/bin/env python3
# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
# Copyright (c) 2026 Synthicsoft Labs LLC
# NULLIFY project creator: Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.
"""Read-only SHA-256 verification of acquired firmware images against trusted manifests."""
import argparse, hashlib, hmac, json, re, sys
from pathlib import Path

def digest(path):
    with Path(path).open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()

def load_manifest(path):
    def unique(pairs):
        result = {}
        for k, v in pairs:
            if k in result: raise ValueError('duplicate manifest key')
            result[k] = v
        return result
    data = json.loads(Path(path).read_text(encoding='utf-8'), object_pairs_hook=unique)
    if not isinstance(data, dict) or set(data) != {'schema','images'} or data['schema'] != 'nullify-fw-v1':
        raise ValueError('invalid manifest schema')
    images = data['images']
    if not isinstance(images, dict) or not images:
        raise ValueError('empty or invalid images')
    for key, value in images.items():
        if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_.-]{0,127}', key) or not isinstance(value, str) or not re.fullmatch(r'[0-9a-f]{64}', value):
            raise ValueError('invalid image identifier or digest')
    return images

def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('manifest', type=Path)
    p.add_argument('image_id')
    p.add_argument('image', type=Path)
    a=p.parse_args(argv)
    try:
        expected=load_manifest(a.manifest)[a.image_id]
        actual=digest(a.image)
        matched=hmac.compare_digest(expected,actual)
        print(json.dumps({'image_id':a.image_id,'expected_sha256':expected,'actual_sha256':actual,'status':'MATCH' if matched else 'MISMATCH'},sort_keys=True))
        return 0 if matched else 1
    except (OSError, ValueError, KeyError, UnicodeError) as exc:
        print(json.dumps({'status':'ERROR','error':str(exc)}),file=sys.stderr)
        return 2

if __name__=='__main__':
    print('NULLIFY | Adam Joseph Rivers — CEO & Founder, Synthicsoft Labs LLC | https://github.com/mitty93-lang/NULLIFY', file=sys.stderr)
    sys.exit(main())
