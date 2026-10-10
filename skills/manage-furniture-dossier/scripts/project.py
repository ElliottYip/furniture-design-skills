#!/usr/bin/env python3
"""Versioned local evidence ledger. Does not grant engineering authority."""
import argparse, hashlib, json, os
from pathlib import Path
from datetime import datetime, timezone
VERSION = '2.2.0-imagen-input'
def digest(p):
 h=hashlib.sha256()
 with Path(p).open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def now():return datetime.now(timezone.utc).isoformat()
def read(p):return json.loads(Path(p).read_text())
def save(p,obj):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);tmp=p.with_suffix(p.suffix+'.tmp');tmp.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n');os.replace(tmp,p)
def relative(p,root):return os.path.relpath(Path(p).resolve(),root)
def resolve(root,p):return (root/p).resolve()
def evidence(path):return {'path':str(Path(path).resolve()),'sha256':digest(path)}
def validate(root,doc):
 errors=[];states={}
 lock=doc.get('locks',[])
 if lock:
  active=lock[-1]
  if digest(resolve(root,active['snapshot']))!=active['spec_sha256']:errors.append('LOCK_SNAPSHOT_DRIFT')
  for f in active['inputs']:
   p=resolve(root,f['path'])
   if not p.is_file() or digest(p)!=f['sha256']:errors.append('SPEC_OR_REFERENCE_DRIFT:'+str(p))
 active_hash=lock[-1]['spec_sha256'] if lock else None
 artifacts=doc.get('artifacts',{})
 def visit(aid,stack):
  if aid in states:return states[aid]
  if aid in stack:errors.append('DEPENDENCY_CYCLE:'+aid);return False
  if aid not in artifacts:errors.append('MISSING_DEPENDENCY:'+aid);return False
  a=artifacts[aid];p=resolve(root,a['path']);good=True
  if not p.is_file() or digest(p)!=a['sha256']:errors.append('ARTIFACT_DRIFT:'+aid);good=False
  for dep in a['depends']:
   if not visit(dep,stack+[aid]):good=False
  if a.get('spec_sha256')!=active_hash:errors.append('SPEC_REVISION_STALE:'+aid);good=False
  if good and a['kind']=='report':
   try:
    report=read(p)
    if not report.get('inputs'):raise ValueError('report has no bound inputs')
    def bindings(value):
     if isinstance(value,dict):
      if 'path' in value and 'sha256' in value:yield value
      for sub in value.values():yield from bindings(sub)
     elif isinstance(value,list):
      for sub in value:yield from bindings(sub)
    for f in bindings(report):
     ip=Path(f['path']);ip=ip if ip.is_absolute() else p.parent/ip
     if not ip.is_file() or digest(ip)!=f['sha256']:raise ValueError('report input changed: '+str(ip))
    spec_inputs=[f for f in report['inputs'] if f.get('role')=='spec']
    if active_hash and (not spec_inputs or any(f['sha256']!=active_hash for f in spec_inputs)):raise ValueError('report is not bound to active spec')
   except (ValueError,KeyError,TypeError) as exc:errors.append('INVALID_REPORT:'+aid+':'+str(exc));good=False
  states[aid]=good;return good
 for aid,a in artifacts.items():
  if a.get('spec_sha256')==active_hash:visit(aid,[])
 return {'valid':not errors,'errors':errors,'artifacts_valid':states,'historical_artifacts':[k for k,v in artifacts.items() if v.get('spec_sha256')!=active_hash],'quality_authority':'HASH_INTEGRITY_ONLY'}
def main():
 ap=argparse.ArgumentParser();ap.add_argument('command',choices=['init','lock','record','validate','status']);ap.add_argument('--project-dir',required=True,type=Path);ap.add_argument('--id');ap.add_argument('--spec',type=Path);ap.add_argument('--reason');ap.add_argument('--path',type=Path);ap.add_argument('--kind',choices=['model','image','parameters','report','reference','other']);ap.add_argument('--depends',nargs='*',default=[])
 a=ap.parse_args();root=a.project_dir.resolve();p=root/'project.json'
 if a.command=='init':
  if p.exists():raise ValueError('project exists; use status')
  if not a.id:raise ValueError('--id required')
  save(p,{'schema':2,'suite_version':VERSION,'product_id':a.id,'created':now(),'locks':[],'artifacts':{}});print(p);return
 doc=read(p)
 if doc.get('schema')!=2:raise ValueError('Explicit migration required for legacy project')
 if a.command=='lock':
  if not a.spec or not a.reason or not a.reason.strip():raise ValueError('--spec and meaningful --reason required')
  specpath=a.spec.resolve();spec=read(specpath);inputs=[{**evidence(specpath),'role':'spec'}]
  if spec.get('schema')!=2:raise ValueError('spec schema must be 2')
  for ref in spec.get('references',[]):
   q=(specpath.parent/ref['path']).resolve()
   if digest(q)!=ref['sha256']:raise ValueError('reference hash mismatch: '+ref['id'])
   inputs.append({**evidence(q),'role':'reference'})
  for f in inputs:f['path']=relative(f['path'],root)
  sh=digest(specpath)
  if doc['locks'] and doc['locks'][-1]['spec_sha256']==sh:raise ValueError('already locked; use status')
  copy=root/'spec-history'/f'{len(doc["locks"])+1:03d}-{sh[:12]}.json';copy.parent.mkdir(parents=True,exist_ok=True);copy.write_bytes(specpath.read_bytes())
  doc['locks'].append({'spec_sha256':sh,'snapshot':relative(copy,root),'inputs':inputs,'reason':a.reason,'at':now()});save(p,doc)
 elif a.command=='record':
  if not a.id or not a.path or not a.kind:raise ValueError('--id --path --kind required')
  if not doc['locks']:raise ValueError('lock reference spec before registering output')
  for dep in a.depends:
   if dep not in doc['artifacts'] or dep==a.id:raise ValueError('missing or circular dependency: '+dep)
  item={**evidence(a.path),'kind':a.kind,'depends':a.depends,'spec_sha256':doc['locks'][-1]['spec_sha256'],'at':now()};item['path']=relative(item['path'],root)
  if a.id in doc['artifacts']:
   old=doc['artifacts'][a.id]
   if any(old[k]!=item[k] for k in ['path','sha256','kind','depends','spec_sha256']):raise ValueError('artifact IDs are immutable; create a new revision')
  else:doc['artifacts'][a.id]=item
  save(p,doc)
 elif a.command=='validate':
  result=validate(root,doc);print(json.dumps(result,ensure_ascii=False,indent=2));raise SystemExit(0 if result['valid'] else 2)
 elif a.command=='status':print(json.dumps(doc,ensure_ascii=False,indent=2))
if __name__=='__main__':
 try:main()
 except (ValueError,KeyError,OSError) as e:raise SystemExit(str(e))
