# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
"""One-command reproducible local product demonstration."""
import argparse,json,pathlib,subprocess,sys
ROOT=pathlib.Path(__file__).resolve().parent
def main():
    p=argparse.ArgumentParser();p.add_argument('destination');a=p.parse_args()
    d=pathlib.Path(a.destination);d.mkdir(mode=0o700,parents=False,exist_ok=False)
    db=d/'programme.sqlite'
    def call(*args):
        r=subprocess.run([sys.executable,'-B',str(ROOT/'grcdesk.py'),'--db',str(db),*map(str,args)],check=True,stdout=subprocess.PIPE,text=True)
        return json.loads(r.stdout)
    call('init','Fictional community library')
    call('import-register',ROOT/'examples/register.json')
    call('risk-add','R-DOC','C-DOC','Retention evidence gap','records','2027-01-15','4','3','mitigate')
    call('action-add','A-DOC','R-DOC','Review and attach retention record','records','2027-01-10')
    call('snapshot','initial','2026-12-23')
    call('evidence-add','E-DOC','C-DOC','2026-12-23',ROOT/'examples/retention-note.txt')
    call('evidence-decide','E-DOC','owner-review','2026-12-23','Reviewed fictional retention record','approved')
    call('action-decide','A-DOC','owner-review','2026-12-23','closed','--evidence','E-DOC')
    call('risk-decide','R-DOC','owner-review','2026-12-23','Evidence and correction reviewed','resolved')
    call('snapshot','reviewed','2026-12-23')
    call('report','2026-12-23','--html',d/'report.html','--csv',d/'worklist.csv')
    (d/'board-trend.json').write_text(json.dumps(call('compare','reviewed','initial'),indent=2)+'\n')
    print(call('export','2026-12-23',d/'audit.zip','--include-approved-evidence'))
    print(call('verify-export',d/'audit.zip'));print(call('verify'))
if __name__=='__main__':main()
