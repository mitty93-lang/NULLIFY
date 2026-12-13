# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
# NULLIFY | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
"""Build an offline data-residency review queue from declared inventory and routes."""
import argparse
from collections import defaultdict, deque
import csv
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import sys

CREDIT = "NULLIFY | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC | https://github.com/mitty93-lang/NULLIFY"
TYPES = {"storage", "replica", "backup", "transfer", "processing"}
MAX_ROWS = 50000
MAX_BYTES = 16 * 1024 * 1024
MAX_WITNESS_STEPS = 250000
ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9._:/@-]{0,127}", re.ASCII)


def err(message):
    raise ValueError(message)


def unique(pairs):
    data = {}
    for k, v in pairs:
        if k in data:
            err("duplicate JSON key")
        data[k] = v
    return data


def parse_input(path):
    path = Path(path)
    if not stat.S_ISREG(path.lstat().st_mode):
        err("input must be a regular file")
    fd = os.open(path, os.O_RDONLY | getattr(os, "O_NONBLOCK", 0)
                 | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_BINARY", 0))
    with os.fdopen(fd, "rb") as f:
        if not stat.S_ISREG(os.fstat(f.fileno()).st_mode):
            err("input must be a regular file")
        raw = f.read(MAX_BYTES + 1)
    if len(raw) > MAX_BYTES:
        err("input exceeds 16 MiB")
    return json.loads(raw, object_pairs_hook=unique), hashlib.sha256(raw).hexdigest()


def fields(obj, expected):
    if type(obj) is not dict or set(obj) != set(expected.split()):
        err("unexpected fields in input record")


def seq(value):
    if type(value) is not list or len(value) > MAX_ROWS:
        err("expected list with at most 50000 entries")
    return value


def ident(value):
    if type(value) is not str or ID.fullmatch(value) is None:
        err("invalid opaque identifier")
    return value


def unique_values(value):
    values = {ident(x) for x in seq(value)}
    if not values or len(values) != len(value):
        err("expected nonempty list with no duplicate identifiers")
    return values


def witness(start, parent, limit):
    steps = []
    n = start
    while parent[n] is not None:
        prev, edge_id = parent[n]
        steps.append(edge_id)
        if len(steps) > limit:
            err("review witnesses exceed output limit; split independent datasets into separate runs")
        n = prev
    return n, steps[::-1]


def map_routes(policy, inventory):
    fields(policy, "location_rules")
    fields(inventory, "nodes datasets routes")
    rules = {}
    for row in seq(policy["location_rules"]):
        fields(row, "class allowed_locations")
        tag = ident(row["class"])
        if tag in rules:
            err("duplicate location rule")
        rules[tag] = unique_values(row["allowed_locations"])
    if not rules:
        err("at least one location rule is required")

    nodes, datasets, routes = {}, {}, defaultdict(list)
    for row in seq(inventory["nodes"]):
        fields(row, "id location")
        node = ident(row["id"])
        if node in nodes:
            err("duplicate node ID")
        nodes[node] = None if row["location"] is None else ident(row["location"])
    for row in seq(inventory["datasets"]):
        fields(row, "id class origins")
        dataset, tag = ident(row["id"]), ident(row["class"])
        origins = unique_values(row["origins"])
        if dataset in datasets or tag not in rules or not origins <= nodes.keys():
            err("duplicate dataset, missing class rule, or unknown origin")
        datasets[dataset] = tag, origins
    if not datasets:
        err("at least one dataset is required")
    ids, lanes = set(), set()
    for row in seq(inventory["routes"]):
        fields(row, "id dataset source destination operation")
        route, dataset, src, dest, op = [ident(row[k]) for k in ("id", "dataset", "source", "destination", "operation")]
        lane = (dataset, src, dest, op)
        if route in ids or lane in lanes:
            err("duplicate route ID or declaration")
        if dataset not in datasets or src not in nodes or dest not in nodes or op not in TYPES:
            err("route refers to unknown dataset, node, or operation")
        ids.add(route)
        lanes.add(lane)
        routes[dataset].append((src, dest, op, route))

    review, summaries = [], []
    witness_count = 0
    for dataset, (tag, origins) in sorted(datasets.items()):
        outgoing = defaultdict(list)
        edges = sorted(routes[dataset], key=lambda r:(r[0],r[1],r[3]))
        for src, dest, _op, route in edges:
            outgoing[src].append((dest, route))
        parent = dict.fromkeys(sorted(origins))
        q = deque(parent)
        while q:
            current = q.popleft()
            for dest, route in outgoing[current]:
                if dest not in parent:
                    parent[dest] = (current,route)
                    q.append(dest)
        before = len(review)
        for node in sorted(parent):
            location = nodes[node]
            if location in rules[tag]:
                continue
            origin, chain = witness(node,parent,MAX_WITNESS_STEPS-witness_count)
            witness_count += len(chain)
            review.append({"dataset":dataset,"class":tag,"reason":"location_unknown" if location is None else "outside_allowed_locations",
                           "node":node,"location":location,"source_origin":origin,"route_ids":chain})
        disconnected = [route for src,dest,op,route in edges if src not in parent]
        for route_id in sorted(disconnected):
            review.append({"dataset":dataset,"class":tag,"reason":"unreachable_route_source",
                           "node":None,"location":None,"source_origin":None,"route_ids":[route_id]})
        summaries.append({"dataset":dataset,"class":tag,"reached_nodes":len(parent),
                          "declared_routes":len(edges),"disconnected_routes":len(disconnected),
                          "review_count":len(review)-before})
    return {"schema_version":1,"summary":{"datasets":len(summaries),"review_rows":len(review),
                                         "catalogue_routes":len(ids)},"datasets":summaries,"review":review}


def main(argv=None):
    print(CREDIT,file=sys.stderr)
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("policy")
    parser.add_argument("inventory")
    parser.add_argument("--format",choices=("json","csv"),default="json")
    parser.add_argument("--require-clear",action="store_true")
    args=parser.parse_args(argv)
    try:
        policy,p= parse_input(args.policy)
        inventory,i= parse_input(args.inventory)
        report=map_routes(policy,inventory)
    except (OSError,ValueError,TypeError,RecursionError) as exc:
        parser.exit(2,f"{exc}\n")
    if args.format=="json":
        report["input_sha256"]={"policy":p,"inventory":i}
        print(json.dumps(report,sort_keys=True,indent=2))
    else:
        keys=("dataset","class","reason","node","location","source_origin","route_ids")
        writer=csv.DictWriter(sys.stdout,fieldnames=keys,lineterminator="\n")
        writer.writeheader()
        for row in report["review"]:
            writer.writerow({**row,"route_ids":";".join(row["route_ids"])})
    return 3 if args.require_clear and report["review"] else 0


if __name__=="__main__":
    raise SystemExit(main())
