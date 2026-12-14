import argparse,json,re,sys
from collections import defaultdict,Counter
def match(d):
 if not isinstance(d,dict) or set(d)!={'bulletins','mappings','deployments'}:raise ValueError('invalid evidence export')
 def tok(s):return isinstance(s,str) and bool(re.fullmatch('[A-Za-z0-9_./:+-]{1,120}',s))
 def arr(x,limit=50000):
  if not isinstance(x,list) or len(x)>limit:raise ValueError('invalid record list')
  return x
 def rev(x):return type(x) is int and 1<=x<=1000000
 b=d['bulletins'];notices={};maps={};dep=defaultdict(lambda:defaultdict(list));seen=set()
 if not isinstance(b,dict):raise ValueError('invalid bulletin report')
 for n in arr(b.get('notices')):
  if not isinstance(n,dict) or any(not tok(n.get(k)) for k in ('publisher','notice')) or not rev(n.get('revision')) or n.get('state') not in ('new','changed','withdrawn','acknowledged'):raise ValueError('invalid bulletin notice')
  k=(n['publisher'],n['notice'])
  if k in notices:raise ValueError('duplicate notice')
  notices[k]=n
 for a in arr(d['mappings']):
  if not isinstance(a,dict) or set(a)!={'publisher','notice','revision','component','affected_versions','remedy_ref'} or any(not tok(a[k]) for k in ('publisher','notice','component','remedy_ref')) or not rev(a['revision']):raise ValueError('invalid mapping')
  k=a['publisher'],a['notice'];c=a['component'];versions=arr(a['affected_versions'],500)
  if k not in notices or not versions or any(not tok(x) for x in versions) or len(set(versions))!=len(versions) or (k,c) in maps:raise ValueError('unknown notice or invalid, duplicate version mapping')
  maps[k,c]=a
 for x in arr(d['deployments']):
  if not isinstance(x,dict) or set(x)!={'deployment','component','version','owner'} or any(not tok(x[k]) for k in ('deployment','component','owner')) or (x['version'] is not None and not tok(x['version'])):raise ValueError('invalid deployment')
  k=x['deployment'],x['component']
  if k in seen:raise ValueError('duplicate deployment-component')
  seen.add(k);dep[x['component']][x['version']].append(x)
 counts=Counter();out=[];size=0
 for (k,c),a in sorted(maps.items()):
  n=notices[k];state=n['state'];items=[]
  if state=='withdrawn':outcome='withdrawn'
  elif n['revision']!=a['revision']:outcome='mapping_needs_current_revision'
  else:
   outcome='evaluated';affected=set(a['affected_versions']);bucket=dep[c]
   incoming=sum(len(bucket[v]) for v in affected|{None})
   if size+incoming>100000:raise ValueError('result exceeds 100000 findings')
   candidates=(x for v in affected|{None} for x in bucket[v])
   for x in sorted(candidates,key=lambda x:x['deployment']):
    if x['version'] is None:kind='inventory_version_unknown'
    elif x['version'] in affected:kind='affected_version_observed'
    else:continue
    items.append({'deployment':x['deployment'],'owner':x['owner'],'status':kind})
    size+=1
    if size>100000:raise ValueError('result exceeds 100000 findings')
  counts.update([outcome]);counts.update(x['status'] for x in items)
  out.append({'publisher':k[0],'notice':k[1],'revision':n['revision'],'component':c,'status':outcome,'remedy_ref':a['remedy_ref'] if outcome=='evaluated' else None,'deployments':items})
 mapped={k for k,c in maps}
 for k,n in sorted(notices.items()):
  if k not in mapped and n['state']!='withdrawn':
   counts['no_mapping']+=1
   out.append({'publisher':k[0],'notice':k[1],'revision':n['revision'],'component':None,'status':'no_mapping','remedy_ref':None,'deployments':[]})
 return {'rows':out,'counts':dict(sorted(counts.items()))}
def unique(pairs):
 out={}
 for k,v in pairs:
  if k in out:raise ValueError('duplicate JSON key')
  out[k]=v
 return out
def main():
 p=argparse.ArgumentParser(description='PatchLink | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC');p.add_argument('input');a=p.parse_args()
 try:
  with open(a.input,'rb') as f:b=f.read(8388609)
  if len(b)>8388608:raise ValueError('maximum 8 MiB')
  print(json.dumps(match(json.loads(b.decode(),object_pairs_hook=unique)),indent=2));return 0
 except (OSError,ValueError,RecursionError) as e:print('PatchLink:',e,file=sys.stderr);return 2
if __name__=='__main__':sys.exit(main())
