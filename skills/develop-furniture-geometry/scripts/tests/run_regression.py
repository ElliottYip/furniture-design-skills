#!/usr/bin/env python3
"""Behavioral regression suite; runs Blender, writes isolated fixtures and evidence."""
import argparse,json,subprocess,sys,shutil,hashlib
from pathlib import Path

def main():
 p=argparse.ArgumentParser();p.add_argument('--blender',required=True);p.add_argument('--out-dir',type=Path,required=True);a=p.parse_args();out=a.out_dir.resolve()
 if out.exists() and any(out.iterdir()):raise ValueError('use an empty test output directory')
 out.mkdir(parents=True,exist_ok=True);scripts=Path(__file__).resolve().parents[1];suite=scripts.parents[1];results=[]
 def run(name,cmd):
  proc=subprocess.run(cmd,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True);(out/(name+'.log')).write_text(proc.stdout)
  # Blender may return 0 even when a Python script raises; test actual evidence below.
  return proc
 def blender(name,file,script,args):return run(name,[a.blender,'--background',str(file),'--python',str(script),'--',*map(str,args)])
 def read(name):return json.loads((out/name).read_text())
 def check(name,condition):
  results.append({'test':name,'passed':bool(condition)});print(name, 'PASS' if condition else 'FAIL',flush=True)
  if not condition:raise AssertionError(name)
 run('fixture',[a.blender,'--background','--factory-startup','--python',str(scripts/'tests/build_fixture.py'),'--','--out-dir',str(out)])
 for name,blend,spec in [('good','good.blend','spec.json'),('wrong-taper','wrong-taper.blend','spec.json'),('floating-leg','floating-leg.blend','spec.json'),('wrong-camera','wrong-camera.blend','spec.json'),('conflict','good.blend','conflict-spec.json'),('incomplete','good.blend','missing-spec.json')]:
  blender(name,out/blend,scripts/'audit_model.py',['--spec',out/spec,'--out',out/(name+'.json'),'--mask-size',96])
 check('valid_taper_passes',read('good.json')['status']=='PASS')
 check('reversed_taper_rejected','upper-smaller' in read('wrong-taper.json')['failed'])
 check('floating_leg_rejected','leg-attaches' in read('floating-leg.json')['failed'])
 check('camera_error_detected',any(s.startswith('front:') for s in read('wrong-camera.json')['failed']))
 check('conflicting_views_rejected','ref' in read('conflict.json')['failed'])
 check('missing_constraints_not_pass',read('incomplete.json')['status']=='INCOMPLETE')
 blender('fit',out/'wrong-camera.blend',scripts/'fit_camera.py',['--spec',out/'spec.json','--view','front','--out-blend',out/'fitted.blend','--out-report',out/'fit.json'])
 fit=read('fit.json');check('camera_fit_improves',fit['final_rms_norm']<fit['initial_rms_norm']*.1)
 blender('fit-audit',out/'fitted.blend',scripts/'audit_model.py',['--spec',out/'spec.json','--out',out/'fit-audit.json','--mask-size',96]);check('camera_fix_restores_match',read('fit-audit.json')['status']=='PASS')
 uvscript=suite/'engineer-upholstery-patterns/scripts/diagnose_uv.py'
 blender('uv',out/'good.blend',uvscript,['--objects','Cover','--spec',out/'spec.json','--unwrap','--out-blend',out/'unwrapped.blend','--out',out/'uv.json','--preview',out/'uv.png'])
 check('real_uv_generated',read('uv.json')['status']=='DIAGNOSTIC_ONLY' and (out/'uv.png').is_file() and read('uv.json')['output']['sha256']==hashlib.sha256((out/'unwrapped.blend').read_bytes()).hexdigest())
 blender('capture',out/'good.blend',scripts/'capture_model.py',['--spec',out/'spec.json','--out-dir',out/'capture','--size',400,'--samples',4])
 capture=read('capture/capture.json');check('snapshot_has_actual_triangles',capture['total_triangles']==26 and (out/'capture/triangles.png').is_file())
 # Evidence invalidation tested separately from geometry quality.
 ledger=suite/'manage-furniture-dossier/scripts/project.py';project=out/'project'
 def projectcmd(name,*args):return run(name,[sys.executable,str(ledger),*args,'--project-dir',str(project)])
 check('project_init',projectcmd('ledger-init','init','--id','fixture').returncode==0)
 check('spec_lock',projectcmd('ledger-lock','lock','--spec',str(out/'spec.json'),'--reason','Synthetic known-truth test constraints').returncode==0)
 check('record_model',projectcmd('ledger-model','record','--id','model','--path',str(out/'good.blend'),'--kind','model').returncode==0)
 check('record_report',projectcmd('ledger-report','record','--id','audit','--path',str(out/'good.json'),'--kind','report','--depends','model').returncode==0)
 check('fresh_evidence_valid',projectcmd('ledger-valid','validate').returncode==0)
 old=(out/'good.blend').read_bytes();(out/'good.blend').write_bytes(old+b'test drift')
 check('changed_model_invalidates_report',projectcmd('ledger-stale','validate').returncode!=0);(out/'good.blend').write_bytes(old)
 ref=(out/'reference.png').read_bytes();(out/'reference.png').write_bytes(ref+b'test drift')
 check('changed_reference_invalidates_check',projectcmd('ledger-ref-stale','validate').returncode!=0);(out/'reference.png').write_bytes(ref)
 check('restored_exact_inputs_valid',projectcmd('ledger-restored','validate').returncode==0)
 (out/'test-results.json').write_text(json.dumps({'passed':all(r['passed'] for r in results),'tests':results},indent=2))
 print('ALL_TESTS_PASSED',len(results))
if __name__=='__main__':main()
