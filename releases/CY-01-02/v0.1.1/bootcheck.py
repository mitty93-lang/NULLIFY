#!/usr/bin/env python3
# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
# Copyright (c) 2026 Synthicsoft Labs LLC
# NULLIFY project creator: Adam Joseph Rivers, CEO & Founder.
# Developed with automated ChatGPT assistance under RIVERS/ATHOS/KAIROS/ALETHEIA.
"""Read-only UEFI Secure Boot state evidence evaluator for Linux efivarfs."""
import argparse
import json
import sys
from pathlib import Path

GUID = '8be4df61-93ca-11d2-aa0d-00e098032b8c'
VERSION = '0.1.1'
DEFAULT = Path('/sys/firmware/efi/efivars')


def read_flag(root, name):
    # efivarfs: four little-endian attribute bytes, then one UINT8 flag.
    with (root / f'{name}-{GUID}').open('rb') as handle:
        raw = handle.read(6)
    if len(raw) != 5 or raw[4] not in (0, 1):
        raise ValueError(f'{name}: expected 4 attribute bytes and a binary flag')
    return {'value': raw[4], 'attributes': int.from_bytes(raw[:4], 'little')}


def assess(root):
    result = {'schema': 'nullify-secureboot-state-v1', 'version': VERSION,
              'source': 'local_efivarfs' if root == DEFAULT else 'supplied_directory',
              'flags': {}, 'errors': {}, 'scope': 'reported_state_only'}
    for name in ('SecureBoot', 'SetupMode'):
        try:
            result['flags'][name] = read_flag(root, name)
        except (OSError, ValueError) as exc:
            result['errors'][name] = str(exc)
    if result['errors']:
        result['status'] = 'UNKNOWN'
        return 2, result
    sb = result['flags']['SecureBoot']['value']
    setup = result['flags']['SetupMode']['value']
    result['status'] = 'EXPECTED_STATE' if (sb, setup) == (1, 0) else 'POLICY_DEVIATION'
    return (0 if result['status'] == 'EXPECTED_STATE' else 1), result


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--efivars', type=Path, default=DEFAULT,
                        help='Linux efivarfs directory or saved evidence directory')
    parser.add_argument('--version', action='version', version=VERSION)
    args = parser.parse_args(argv)
    code, result = assess(args.efivars)
    print(json.dumps(result, sort_keys=True))
    return code


if __name__ == '__main__':
    print('NULLIFY | Adam Joseph Rivers — CEO & Founder, Synthicsoft Labs LLC | https://github.com/mitty93-lang/NULLIFY', file=sys.stderr)
    sys.exit(main())
