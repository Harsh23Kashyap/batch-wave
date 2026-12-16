"""Execute calibration, persist its choices, then run untouched evaluation cases."""
from pathlib import Path
import gzip,hashlib,json,platform,sys,time,traceback
from policies import ARMS,execute,rounds
R=Path(__file__).resolve().parent

def workload(case):
 families=[tuple(range(i*case['M'],(i+1)*case['M'])) for i in range(case['F'])]
 return families,case['representatives'],[v=='1' for v in case['truth']]

def choose(rows,capacities):
 choices={}
 for capacity in capacities:
  candidate=[]
  for arm in ARMS:
   subset=[r for r in rows if r['capacity']==capacity and r['arm']==arm]
   if len(subset)!=320:raise ValueError('Incomplete calibration')
   candidate.append((sum(r['rounds'] for r in subset),sum(r['tests'] for r in subset),ARMS.index(arm),arm))
  choices[str(capacity)]=min(candidate)[3]
 return choices

def main(out):
 out.mkdir(exist_ok=False);frozen=json.loads((R/'FREEZE.json').read_text())
 for name,digest in frozen['files'].items():assert hashlib.sha256((R/name).read_bytes()).hexdigest()==digest,name
 inputs=json.loads((R/'scenario-inputs.json').read_text());cases=inputs['cases'];capacities=inputs['capacities'];rows=[]
 assert len(cases)==800 and len({c['id'] for c in cases})==800
 (out/'started.json').write_text(json.dumps({'started_utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'python':sys.version,'platform':platform.platform(),'input_sha256':hashlib.sha256((R/'scenario-inputs.json').read_bytes()).hexdigest()},indent=2)+'\n')
 for phase,expected in [('calibration',320),('evaluation',480)]:
  selected=[c for c in cases if c['phase']==phase];assert len(selected)==expected
  if phase=='evaluation':assert (out/'selection.json').exists(),'Freeze calibration choices before evaluation'
  with gzip.open(out/f'{phase}-traces.jsonl.gz','wt',encoding='utf-8',newline='\n') as traces:
   for case in selected:
    families,reps,truth=workload(case)
    for arm in ARMS:
     trace=execute(arm,families,reps,truth)
     if trace['predictions']!=truth:raise RuntimeError(f'Decoding mismatch: {case["id"]}, {arm}')
     traces.write(json.dumps({'case_id':case['id'],**trace},separators=(',',':'))+'\n')
     for capacity in capacities:rows.append({'case_id':case['id'],'phase':phase,'stratum':case['stratum'],'arm':arm,'capacity':capacity,'tests':trace['tests'],'rounds':rounds(trace,capacity),'decoded_all':True})
    print(json.dumps({'event':'case_complete','phase':phase,'id':case['id']}),flush=True)
  if phase=='calibration':
   (out/'calibration-metrics.json').write_text(json.dumps(rows,separators=(',',':'))+'\n')
   choices=choose(rows,capacities)
   (out/'selection.json').write_text(json.dumps({'choices':choices,'calibration_rows':len(rows),'calibration_metrics_sha256':hashlib.sha256((out/'calibration-metrics.json').read_bytes()).hexdigest(),'calibration_trace_sha256':hashlib.sha256((out/'calibration-traces.jsonl.gz').read_bytes()).hexdigest(),'evaluation_policy_traces_executed_at_selection':False},indent=2)+'\n')
 (out/'metrics.json').write_text(json.dumps(rows,separators=(',',':'))+'\n')
 names=['started.json','calibration-metrics.json','selection.json','metrics.json','calibration-traces.jsonl.gz','evaluation-traces.jsonl.gz']
 (out/'terminal.json').write_text(json.dumps({'state':'complete','cases':800,'policy_traces':4800,'metrics':19200,'evaluation_cases':480,'all_decoded':True,'finished_utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'files':{name:hashlib.sha256((out/name).read_bytes()).hexdigest() for name in names}},indent=2)+'\n')

if __name__=='__main__':
 out=Path(sys.argv[1])
 try:main(out)
 except Exception:
  if out.exists() and not (out/'FIRST_FAILURE.txt').exists():(out/'FIRST_FAILURE.txt').write_text(traceback.format_exc())
  raise
