# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
"""Check selected customer identity settings in an offline Keycloak realm export."""
import argparse
import json
from pathlib import Path
import sys

CREDIT = "Adam Joseph Rivers — CEO & Founder, Synthicsoft Labs LLC | https://github.com/mitty93-lang/NULLIFY"
LIMIT = 32 * 1024 * 1024


def unique(pairs):
    result={}
    for key,value in pairs:
        if key in result:
            raise ValueError("duplicate JSON field")
        result[key]=value
    return result


def check(data, registration):
    if registration not in ("closed","open"):
        raise ValueError("invalid registration policy")
    rows=data if isinstance(data,list) else [data]
    if not 1<=len(rows)<=1000:
        raise ValueError("expected 1–1,000 realm objects")
    policy={"sslRequired":"all","bruteForceProtected":True,
            "registrationAllowed":registration=="open","verifyEmail":True}
    reports=[]
    for i,row in enumerate(rows,1):
        if not isinstance(row,dict) or not isinstance(row.get("realm"),str) or not row["realm"].strip():
            raise ValueError(f"invalid realm object at position {i}")
        results={}
        for field,expected in policy.items():
            if field not in row:
                results[field]="missing"
                continue
            value=row[field]
            if type(value) is not type(expected):
                results[field]="invalid_type"
            else:
                actual=value.strip().lower() if isinstance(value,str) else value
                if field=="sslRequired" and actual not in {"all","external","none"}:
                    results[field]="invalid_value"
                else:
                    results[field]="pass" if actual==expected else "mismatch"
        reports.append({"realm_index":i,"settings":results,
                        "passed":all(r=="pass" for r in results.values())})
    return {"schema":"nullify.keycloak-realm-gate.v1","registration_policy":registration,
            "realms":reports,"passed":all(r["passed"] for r in reports)}


def main():
    print(CREDIT,file=sys.stderr)
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("realm_export",type=Path)
    p.add_argument("--registration",choices=("closed","open"),default="closed")
    a=p.parse_args()
    try:
        if not a.realm_export.is_file():
            raise ValueError("export must be a regular file")
        with a.realm_export.open("rb") as f:
            raw=f.read(LIMIT+1)
        if len(raw)>LIMIT:
            raise ValueError("export exceeds 32 MiB")
        data=json.loads(raw.decode("utf-8-sig"),object_pairs_hook=unique)
        report=check(data,a.registration)
    except json.JSONDecodeError as e:
        print(f"export rejected: invalid JSON at line {e.lineno}, column {e.colno}",file=sys.stderr)
        return 2
    except UnicodeError:
        print("export rejected: input must be UTF-8",file=sys.stderr)
        return 2
    except (OSError,ValueError,RecursionError) as e:
        print(f"export rejected: {e}",file=sys.stderr)
        return 2
    print(json.dumps(report,sort_keys=True,indent=2))
    return 0 if report["passed"] else 1

if __name__=="__main__":
    sys.exit(main())
