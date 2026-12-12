# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
# NULLIFY | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
"""Enforce a defined Linux pod security baseline on saved Kubernetes JSON."""
import argparse,json,sys
from pathlib import Path

CREDIT="NULLIFY | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC | https://github.com/mitty93-lang/NULLIFY"
VERSIONS={"Pod":"v1","Deployment":"apps/v1","DaemonSet":"apps/v1","StatefulSet":"apps/v1",
          "Job":"batch/v1","CronJob":"batch/v1"}


def unique(pairs):
    out={}
    for k,v in pairs:
        if k in out:raise ValueError("duplicate JSON field: "+k)
        out[k]=v
    return out


def constant(s):raise ValueError("unknown JSON constant: "+s)


def obj(v,label):
    if not isinstance(v,dict):raise ValueError("expected object: "+label)
    return v


def at(v,key):
    return obj(v.get(key),key)


def arr(v,key,required=False):
    result=v.get(key,[])
    if not isinstance(result,list) or (required and not result):
        raise ValueError("expected array: "+key)
    return [obj(x,key) for x in result]


def flatten(document):
    o=obj(document,"manifest")
    if o.get("kind")=="List":
        if o.get("apiVersion")!="v1":raise ValueError("List requires apiVersion v1")
        yield from arr(o,"items",True)
    else:yield o


def assess(manifest):
    kind=manifest.get("kind")
    if not isinstance(kind,str) or kind not in VERSIONS or manifest.get("apiVersion")!=VERSIONS[kind]:
        raise ValueError("unsupported workload kind or apiVersion")
    meta=at(manifest,"metadata")
    name=meta.get("name") or meta.get("generateName")
    ns=meta.get("namespace","default")
    if not isinstance(name,str) or not name or not isinstance(ns,str) or not ns:
        raise ValueError("workload requires a name or generateName and valid namespace")
    spec=at(manifest,"spec")
    if kind=="CronJob":spec=at(at(spec,"jobTemplate"),"spec")
    if kind!="Pod":spec=at(at(spec,"template"),"spec")
    if obj(spec.get("os",{}),"os").get("name","linux")!="linux":
        raise ValueError("only Linux pod specifications are supported")
    pod_sc=obj(spec.get("securityContext",{}),"pod securityContext")
    findings=[]
    def fail(rule,path):
        findings.append({"rule":rule,"path":path})
    for k in ("hostNetwork","hostPID","hostIPC"):
        if spec.get(k,False) is not False:fail("host_namespace_disallowed","podSpec."+k)
    for i,v in enumerate(arr(spec,"volumes")):
        if "hostPath" in v:fail("host_path_disallowed",f"podSpec.volumes[{i}].hostPath")
    seen=set()
    for group in ("containers","initContainers","ephemeralContainers"):
        for c in arr(spec,group,required=group=="containers"):
            cname=c.get("name")
            if not isinstance(cname,str) or not cname or cname in seen:raise ValueError("invalid or duplicate container name")
            seen.add(cname)
            path=f"podSpec.{group}[{cname}]"
            sc=obj(c.get("securityContext",{}),"container securityContext")
            if sc.get("privileged",False) is not False:fail("privileged_disallowed",path+".securityContext.privileged")
            if sc.get("allowPrivilegeEscalation") is not False:fail("privilege_escalation_must_be_false",path+".securityContext.allowPrivilegeEscalation")
            if sc.get("runAsNonRoot",pod_sc.get("runAsNonRoot")) is not True:fail("must_run_as_non_root",path+".securityContext.runAsNonRoot")
            uid=sc.get("runAsUser",pod_sc.get("runAsUser"))
            if uid is not None and (type(uid) is not int or uid<=0):fail("uid_must_be_positive",path+".securityContext.runAsUser")
            sec=obj(sc.get("seccompProfile",pod_sc.get("seccompProfile",{})),"seccomp profile")
            if sec.get("type")!="RuntimeDefault":
                fail("seccomp_runtime_default_required",path+".securityContext.seccompProfile")
            cap=obj(sc.get("capabilities",{}),"capabilities")
            drop,add=cap.get("drop",[]),cap.get("add",[])
            if not isinstance(drop,list) or not all(isinstance(x,str) for x in drop) or "ALL" not in drop:
                fail("drop_all_capabilities",path+".securityContext.capabilities.drop")
            if not isinstance(add,list) or any(x!="NET_BIND_SERVICE" for x in add):
                fail("capability_add_not_allowed",path+".securityContext.capabilities.add")
            for i,p in enumerate(arr(c,"ports")):
                host_port=p.get("hostPort",0)
                if type(host_port) is not int or host_port!=0:
                    fail("host_port_disallowed",f"{path}.ports[{i}].hostPort")
    return {"kind":kind,"namespace":ns,"name":name,"findings":findings}


def gate(sources):
    workloads=[]; seen=set()
    for label,doc in sources:
        for m in flatten(doc):
            w=assess(m)
            key=w["kind"],w["namespace"],w["name"]
            if key in seen:raise ValueError(f"duplicate workload: {key}")
            seen.add(key)
            w["input"]=label;workloads.append(w)
            if len(workloads)>5000:raise ValueError("workload count exceeds 5000")
    if not workloads:raise ValueError("no workloads evaluated")
    n=sum(len(w["findings"]) for w in workloads)
    return {"policy":"nullify.linux-pod-ci-baseline.v1","allowed":n==0,"findings":n,"workloads":workloads}


def main():
    print(CREDIT,file=sys.stderr)
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("manifest",nargs="+",type=Path)
    a=p.parse_args()
    def sources():
        for file in a.manifest:
            if not file.is_file() or file.stat().st_size>8*1024*1024:
                raise ValueError("expected regular JSON file up to 8 MiB")
            yield file.name,json.loads(file.read_text(encoding="utf-8-sig"),object_pairs_hook=unique,parse_constant=constant)
    try:r=gate(sources())
    except (OSError,ValueError,RecursionError) as e:
        print(f"invalid workload input: {e}",file=sys.stderr)
        return 2
    print(json.dumps(r,indent=2,sort_keys=True))
    return 0 if r["allowed"] else 1


if __name__=="__main__":
    sys.exit(main())
