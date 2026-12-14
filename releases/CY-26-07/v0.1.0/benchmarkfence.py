import argparse,hashlib,json,re,sys
from collections import Counter,defaultdict
SPLITS=('train','validation','test')
def assess(d):
 if not isinstance(d,dict) or set(d)!={'records','min_test_per_label','require_holdout_sources'}:raise ValueError('invalid dataset manifest')
 min_test=d['min_test_per_label'];held=d['require_holdout_sources'];rows=d['records']
 if type(min_test) is not int or not 1<=min_test<=10000 or type(held) is not bool or not isinstance(rows,list) or not 1<=len(rows)<=100000:raise ValueError('invalid integrity contract')
 def token(x):return isinstance(x,str) and bool(re.fullmatch('[A-Za-z0-9._-]{1,100}',x))
 seen=set();families=defaultdict(set);digests=defaultdict(set);sources=defaultdict(set);labels=defaultdict(Counter);raw=[]
 for r in rows:
  if not isinstance(r,dict) or set(r)!={'id','group','label','split','source','sha256'} or any(not token(r[k]) for k in ('id','group','label','source')) or r['split'] not in SPLITS or not isinstance(r['sha256'],str) or not re.fullmatch('[a-f0-9]{64}',r['sha256']) or r['id'] in seen:raise ValueError('invalid or duplicate benchmark record')
  rid,g,l,s,v,h=(r[k] for k in ('id','group','label','split','source','sha256'))
  seen.add(rid);families[g].add(s);digests[h].add(s);sources[v].add(s);labels[l][s]+=1;raw.append([rid,g,l,s,v,h])
 overlap_groups=Counter();overlap_fps=Counter();overlap_sources=Counter()
 def overlaps(mapping,counts,test_only=False):
  for v in mapping.values():
   for i,a in enumerate(SPLITS):
    for b in SPLITS[i+1:]:
     if a in v and b in v and (not test_only or 'test' in (a,b)):counts[a+'__'+b]+=1
 overlaps(families,overlap_groups);overlaps(digests,overlap_fps);overlaps(sources,overlap_sources,True)
 coverage={k:{**dict((j,v[j]) for j in SPLITS),'test_shortfall':max(0,min_test-v['test'])} for k,v in sorted(labels.items())}
 fingerprint=hashlib.sha256(json.dumps(sorted(raw),separators=(',',':')).encode()).hexdigest()
 counts=Counter(x[3] for x in raw)
 issues=[]
 if any(not counts[k] for k in SPLITS):issues.append('missing_split')
 if overlap_groups:issues.append('cross_split_groups')
 if overlap_fps:issues.append('cross_split_content')
 if held and overlap_sources:issues.append('test_source_not_held_out')
 if any(x['test_shortfall'] for x in coverage.values()):issues.append('test_label_shortfall')
 return {'manifest_sha256':fingerprint,'valid_for_declared_checks':not issues,'issues':issues,'split_counts':dict((k,counts[k]) for k in SPLITS),'label_coverage':coverage,'group_overlap_counts':dict(sorted(overlap_groups.items())),'content_overlap_counts':dict(sorted(overlap_fps.items())),'test_source_overlap_counts':dict(sorted(overlap_sources.items()))}
def unique(pairs):
 d={}
 for k,v in pairs:
  if k in d:raise ValueError('duplicate JSON key')
  d[k]=v
 return d
def main():
 p=argparse.ArgumentParser(description='BenchmarkFence | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC');p.add_argument('manifest');a=p.parse_args()
 try:
  with open(a.manifest,'rb') as f:b=f.read(12*1024*1024+1)
  if len(b)>12*1024*1024:raise ValueError('maximum 12 MiB')
  r=assess(json.loads(b.decode(),object_pairs_hook=unique))
  print(json.dumps(r,indent=2));return 0 if r['valid_for_declared_checks'] else 1
 except (OSError,ValueError,RecursionError) as e:print('BenchmarkFence:',e,file=sys.stderr);return 2
if __name__=='__main__':sys.exit(main())
