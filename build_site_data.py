"""Project complete saved traces into a bounded review desk; never rerun policies."""
from pathlib import Path
from collections import defaultdict
import gzip,hashlib,json
R=Path(__file__).resolve().parent
for name,h in json.loads((R/'SCIENCE_SEALS.json').read_text())['files'].items():assert hashlib.sha256((R/name).read_bytes()).hexdigest()==h,name
inputs=json.loads((R/'scenario-inputs.json').read_text());cases=[c for c in inputs['cases'] if c['phase']=='evaluation'];a=json.loads((R/'first-results/analysis.json').read_text());lookup={c['id']:c for c in cases};traces={c['id']:{} for c in cases}
with gzip.open(R/'first-results/evaluation-traces.jsonl.gz','rt') as handle:
 for line in handle:
  t=json.loads(line);traces[t['case_id']][t['arm']]={'tests':t['tests'],'batch_sizes':[len(b['queries']) for b in t['batches']],'batch_positive':[sum(b['outcomes']) for b in t['batches']]}
records=[]
for c in cases:
 records.append({k:c[k] for k in ['id','F','M','q','p','stratum','replicate']} if 'replicate' in c else {k:c[k] for k in ['id','F','M','q','p','stratum']})
 records[-1].update(positive_components=c['truth'].count('1'),policies=traces[c['id']])
strata=[]
for stratum in sorted({c['stratum'] for c in cases}):
 group=[r for r in records if r['stratum']==stratum]
 for capacity in inputs['capacities']:
  for arm in group[0]['policies']:
   tests=[r['policies'][arm]['tests'] for r in group];rounds=[sum((n+capacity-1)//capacity for n in r['policies'][arm]['batch_sizes']) for r in group]
   strata.append({'stratum':stratum,'capacity':capacity,'arm':arm,'cases':len(group),'mean_tests':sum(tests)/len(group),'mean_rounds':sum(rounds)/len(group)})
limits=['Synthetic, noiseless OR tests with equal unit duration; no production or clinical measurements.','The selector chooses the simple family-screen control at capacity eight: no gain over that control.','Fixed batch barriers; this is not an optimal work-conserving scheduler.','Independent source abstraction, not original paper figures or an optimized author implementation.','The R=M arm retains a literal final BSA call even when some negatives can already be inferred.','Bootstrap uncertainty is conditional on the registered mixture; it is not uncertainty about real systems.','Saved traces only. Changing capacity recalculates their round costs; it does not execute new tests.']
out={'name':'Batch Wave','cases':records,'summary':a['evaluation_summary'],'strata':strata,'primary':a['primary'],'strong_controls':a['strong_controls'],'choices':a['choices'],'capacities':inputs['capacities'],'limits':limits,'analysis_sha256':hashlib.sha256((R/'first-results/analysis.json').read_bytes()).hexdigest(),'freeze_sha256':hashlib.sha256((R/'FREEZE.json').read_bytes()).hexdigest()}
s=R/'site';s.mkdir(exist_ok=True);p=s/'evidence.json';p.write_text(json.dumps(out,separators=(',',':'))+'\n');(s/'integrity.js').write_text('export const evidenceHash='+json.dumps(hashlib.sha256(p.read_bytes()).hexdigest())+';\n');print(json.dumps({'cases':len(records),'trace_projections':sum(len(r['policies']) for r in records),'stratum_rows':len(strata),'bytes':p.stat().st_size}))
