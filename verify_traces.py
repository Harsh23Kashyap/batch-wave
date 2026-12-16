"""Verify saved tests and aggregates without importing policy execution code."""
from pathlib import Path
from collections import Counter,defaultdict
import gzip,hashlib,json,sys
R=Path(__file__).resolve().parent
ARMS=('individual','family_screen','global_bsa','global_tree','community_r1','community_all')

def verify(out):
 terminal=json.loads((out/'terminal.json').read_text());assert terminal['state']=='complete'
 for name,h in terminal['files'].items():assert hashlib.sha256((out/name).read_bytes()).hexdigest()==h,name
 inputs=json.loads((R/'scenario-inputs.json').read_text());cases={c['id']:c for c in inputs['cases']};capacities=inputs['capacities'];metrics=json.loads((out/'metrics.json').read_text());lookup={(r['case_id'],r['arm'],r['capacity']):r for r in metrics};assert len(lookup)==len(metrics)==19200
 seen=set();test_count=0;trace_count=0
 for phase,count in [('calibration',320),('evaluation',480)]:
  with gzip.open(out/f'{phase}-traces.jsonl.gz','rt') as handle:
   for line in handle:
    trace=json.loads(line);case=cases[trace['case_id']];assert case['phase']==phase
    key=trace['case_id'],trace['arm'];assert key not in seen;seen.add(key)
    truth=[v=='1' for v in case['truth']];assert trace['predictions']==truth
    sizes=[]
    for batch in trace['batches']:
     assert len(batch['queries'])==len(batch['outcomes']) and batch['queries']
     sizes.append(len(batch['queries']))
     for pool,result in zip(batch['queries'],batch['outcomes']):
      assert pool and len(pool)==len(set(pool)) and all(isinstance(i,int) and 0<=i<len(truth) for i in pool)
      assert bool(sum(truth[i] for i in pool))==result;test_count+=1
    assert sum(sizes)==trace['tests']
    for capacity in capacities:
     # Enumerate each submitted wave's capacity chunks, independently of rounds().
     waves=sum(len(list(range(0,size,capacity))) for size in sizes)
     row=lookup[trace['case_id'],trace['arm'],capacity]
     assert row=={'case_id':case['id'],'phase':phase,'stratum':case['stratum'],'arm':trace['arm'],'capacity':capacity,'tests':sum(sizes),'rounds':waves,'decoded_all':True}
    trace_count+=1
  assert sum(c['phase']==phase for c in cases.values())==count
 assert seen=={(c,arm) for c in cases for arm in ARMS}
 selection=json.loads((out/'selection.json').read_text());calibration=json.loads((out/'calibration-metrics.json').read_text());assert calibration==[r for r in metrics if r['phase']=='calibration']
 assert selection['evaluation_policy_traces_executed_at_selection'] is False
 assert selection['calibration_metrics_sha256']==hashlib.sha256((out/'calibration-metrics.json').read_bytes()).hexdigest()
 assert selection['calibration_trace_sha256']==hashlib.sha256((out/'calibration-traces.jsonl.gz').read_bytes()).hexdigest()
 for capacity in capacities:
  costs=[]
  for arm in ARMS:
   rows=[r for r in calibration if r['capacity']==capacity and r['arm']==arm];assert len(rows)==320
   costs.append((sum(r['rounds'] for r in rows),sum(r['tests'] for r in rows),ARMS.index(arm),arm))
  assert min(costs)[3]==selection['choices'][str(capacity)]
 return {'passed':True,'independent_policy_traces_checked':trace_count,'individual_OR_observations_checked':test_count,'metric_rows_checked':len(metrics),'calibration_choices_checked':4,'source_policy_imported':False,'scope':'Saved observation/decoding/scheduling aggregates checked; source inspection establishes generator information boundary and selection ordering.'}

if __name__=='__main__':
 out=Path(sys.argv[1]);receipt=verify(out);p=out/'independent-validation.json';assert not p.exists();p.write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt))
