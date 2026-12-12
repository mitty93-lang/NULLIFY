# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
# NULLIFY | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
"""Check declared trust-boundary flows against a user-defined control policy."""
import argparse
import json
import re
import sys
from pathlib import Path

CREDIT = ("Adam Joseph Rivers — CEO & Founder, Synthicsoft Labs LLC | "
          "https://github.com/mitty93-lang/NULLIFY")
LIMIT = 8 * 1024 * 1024
MAX_BINDINGS = 200_000
ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9._:-]{0,95}")


def pairs(items):
    out = {}
    for key, val in items:
        if key in out:
            raise ValueError("duplicate JSON key")
        out[key] = val
    return out


def invalid_constant(_):
    raise ValueError("invalid JSON constant")


def load(path):
    if not path.is_file():
        raise ValueError("model is not a regular file")
    with path.open("rb") as stream:
        raw = stream.read(LIMIT + 1)
    if len(raw) > LIMIT:
        raise ValueError("model exceeds 8 MiB")
    return json.loads(raw.decode("utf-8"), object_pairs_hook=pairs,
                      parse_constant=invalid_constant)


def fields(row, keys, label):
    if not isinstance(row, dict) or row.keys() != set(keys.split()):
        raise ValueError("invalid " + label + " fields")
    return row


def token(x):
    if not isinstance(x, str) or ID.fullmatch(x) is None:
        raise ValueError("expected an identifier of 1–96 ASCII characters")
    return x


def ids(x, label, *, mandatory=True):
    if not isinstance(x, list) or (mandatory and not x):
        raise ValueError("invalid " + label + " list")
    out = {token(y) for y in x}
    if len(out) != len(x):
        raise ValueError("duplicate " + label)
    return out


def seq(x, label):
    if not isinstance(x, list):
        raise ValueError("invalid " + label + " list")
    return x


def validate(model):
    d = fields(model, "zones classes nodes flows policies evidence", "model")
    zones = ids(d["zones"], "zone")
    kinds = ids(d["classes"], "class")
    nodes, rules = {}, {}
    for raw in seq(d["nodes"], "node"):
        n = fields(raw, "id zone", "node")
        name, zone = token(n["id"]), token(n["zone"])
        if name in nodes or zone not in zones:
            raise ValueError("duplicate node or unknown zone")
        nodes[name] = zone
    flows = {}
    for raw in seq(d["flows"], "flow"):
        f = fields(raw, "id from to class", "flow")
        name, src, dst, kind = (token(f[k]) for k in ("id","from","to","class"))
        if name in flows or src not in nodes or dst not in nodes or kind not in kinds:
            raise ValueError("duplicate flow, unknown node or unknown class")
        flows[name] = nodes[src], nodes[dst], kind
    if not flows:
        raise ValueError("model needs at least one flow")
    for raw in seq(d["policies"], "policy"):
        p = fields(raw, "from_zone to_zone class controls", "policy")
        key = tuple(token(p[k]) for k in ("from_zone","to_zone","class"))
        if (key in rules or key[0] not in zones or key[1] not in zones
                or key[0] == key[1] or key[2] not in kinds):
            raise ValueError("duplicate policy, same-zone rule or unknown selector")
        rules[key] = ids(p["controls"], "required control")
    evidence = {}
    for raw in seq(d["evidence"], "evidence"):
        e = fields(raw, "flow control owner reference", "evidence")
        f, c, owner, ref = (token(e[k]) for k in ("flow","control","owner","reference"))
        if f not in flows or flows[f][0] == flows[f][1] or (f,c) in evidence:
            raise ValueError("duplicate evidence or non-crossing/unknown flow")
        if c not in rules.get(flows[f],set()):
            raise ValueError("evidence control is not required for that flow")
        evidence[f,c] = owner,ref
    return flows,rules,evidence


def audit(model):
    flows,rules,evidence = validate(model)
    if sum(len(rules[key]) for key in flows.values() if key in rules) > MAX_BINDINGS:
        raise ValueError("model exceeds 200,000 flow/control bindings")
    results = []
    for name,key in sorted(flows.items()):
        a,b,k = key
        if a == b:
            continue
        need = rules.get(key)
        missing = sorted(c for c in need or () if (name,c) not in evidence)
        results.append({"flow":name,"from_zone":a,"to_zone":b,"class":k,
                        "status":"no_policy" if need is None else ("gap" if missing else "covered"),
                        "required":sorted(need or ()),"missing":missing})
    return {"flows":len(flows),"boundary_crossings":len(results),
            "blocked_crossings":sum(x["status"]!="covered" for x in results),
            "results":results}


def main():
    print(CREDIT,file=sys.stderr)
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("model",type=Path)
    args = p.parse_args()
    try:
        result = audit(load(args.model))
    except (OSError, ValueError, RecursionError) as exc:
        print("boundary audit:",exc,file=sys.stderr)
        return 2
    print(json.dumps(result,indent=2))
    return int(result["blocked_crossings"] > 0)


if __name__ == "__main__":
    sys.exit(main())
