# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
"""Generate a platform-security retest plan from saved firmware evidence."""
import argparse
import hashlib
import hmac
import json
import sys
from pathlib import Path
import firmware_assessment as fw

SEVERITY={'wrong_device':0,'baseline_outside_window':1,'nonindependent_source':2,'mismatch':3,'missing':4,'stale':5}
ACTIONS={
    'wrong_device': 'Verify device selection before importing any evidence',
    'baseline_outside_window': 'Obtain a current independently approved baseline',
    'nonindependent_source': 'Use an evidence collector independent of the baseline authority',
    'mismatch': 'Have the assigned control owner inspect the difference and submit a retest',
    'missing': 'Collect the missing authorized observation and submit a retest',
    'stale': 'Collect a fresh authorized observation and submit a retest',
}
def digest(raw): return hashlib.sha256(raw).hexdigest()
def decode(raw): return json.loads(raw.decode('utf-8'), object_pairs_hook=fw.pairs)
def plan(baseline, observation, baseline_pin, observation_pin, now):
    if not hmac.compare_digest(digest(baseline),fw.pin(baseline_pin)):
        raise ValueError('baseline pin mismatch')
    if not hmac.compare_digest(digest(observation),fw.pin(observation_pin)):
        raise ValueError('observation pin mismatch')
    assessment=fw.audit(decode(baseline),decode(observation),now)
    project_pin=hashlib.sha256((baseline_pin+':'+assessment['device']).encode()).hexdigest()
    rows=assessment['controls']
    tickets=[]
    def add(controls,state,owner):
        task_key=hashlib.sha256((project_pin+':'+':'.join(controls)).encode()).hexdigest()[:24]
        tickets.append(dict(ticket=task_key,controls=controls,status=state,owner=owner,action=ACTIONS[state]))
    if not assessment['ready']:
        state=rows[0]['status']
        if state in ('wrong_device','baseline_outside_window'):
            add([r['control'] for r in rows],state,assessment['baseline_authority'])
        else:
            for r in sorted(rows,key=lambda r:(SEVERITY.get(r['status'],99),r['control'])):
                if r['status']!='match':
                    add([r['control']],r['status'],r['owner'])
    return {'schema':'nullify.firmware.retest-plan/v1','as_of':now.isoformat(),
            'baseline_sha256':baseline_pin,'observation_sha256':observation_pin,
            'device_ref':project_pin,'evidence_ready':assessment['ready'],
            'tickets':tickets,'writes_to_device':False}
def main(argv=None):
    print('Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC, https://github.com/mitty93-lang/NULLIFY',file=sys.stderr)
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('baseline',type=Path);p.add_argument('observation',type=Path)
    p.add_argument('--baseline-sha256',required=True);p.add_argument('--observation-sha256',required=True)
    p.add_argument('--as-of',required=True)
    args=p.parse_args(argv)
    try:
        result=plan(fw.read(args.baseline),fw.read(args.observation),args.baseline_sha256,args.observation_sha256,fw.day(args.as_of))
    except (OSError,ValueError,RecursionError) as exc:
        print(f'Input rejected: {exc}',file=sys.stderr);return 2
    print(json.dumps(result,sort_keys=True))
    return int(not result['evidence_ready'])
if __name__=='__main__':
    raise SystemExit(main())
