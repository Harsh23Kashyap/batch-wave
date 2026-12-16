"""Check protected science and every saved-trace projection before publication."""
from pathlib import Path
from collections import defaultdict
from decimal import Decimal,getcontext
import gzip,hashlib,json
R=Path(__file__).resolve().parent
read=lambda p:json.loads((R/p).read_text())
for n,h in read('SCIENCE_SEALS.json')['files'].items():assert hashlib.sha256((R/n).read_bytes()).hexdigest()==h,n
a=read('first-results/analysis.json');d=read('site/evidence.json');inputs=read('scenario-inputs.json');cases={c['id']:c for c in inputs['cases'] if c['phase']=='evaluation'}
assert len(cases)==len(d['cases'])==480 and len({c['id'] for c in d['cases']})==480
projected={c['id']:c for c in d['cases']};count=0
with gzip.open(R/'first-results/evaluation-traces.jsonl.gz','rt') as f:
 for line in f:
  t=json.loads(line);p=projected[t['case_id']]['policies'][t['arm']]
  assert p=={'tests':t['tests'],'batch_sizes':[len(b['queries']) for b in t['batches']],'batch_positive':[sum(b['outcomes']) for b in t['batches']]};count+=1
assert count==2880
for id,c in cases.items():
 p=projected[id]
 assert all(p[k]==c[k] for k in ['F','M','q','p','stratum'])
 assert p['positive_components']==c['truth'].count('1') and len(p['policies'])==6
metrics=read('first-results/metrics.json');lookup={(r['case_id'],r['arm'],r['capacity']):r for r in metrics}
for row in d['strata']:
 group=[c for c in cases.values() if c['stratum']==row['stratum']];assert len(group)==row['cases']==40
 for field in ['tests','rounds']:assert row['mean_'+field]==sum(lookup[c['id'],row['arm'],row['capacity']][field] for c in group)/40
assert len(d['strata'])==288 and d['summary']==a['evaluation_summary'] and d['primary']==a['primary']
getcontext().prec=40
pairs=[lookup[id,a['choices']['8'],8]['rounds']-lookup[id,'community_all',8]['rounds'] for id in cases]
mean=sum(map(Decimal,pairs))/Decimal(480)
assert abs(mean-Decimal(str(a['primary']['mean_selected_minus_community_all_rounds'])))<Decimal('1e-12')
assert [sum(v<0 for v in pairs),sum(v>0 for v in pairs),sum(v==0 for v in pairs)]==[396,83,1]
assert a['choices']['8']=='family_screen' and a['strong_controls']['family_screen']['mean_selected_minus_control_rounds']==0
expected=json.loads((R/'site/integrity.js').read_text().removeprefix('export const evidenceHash=').strip().removesuffix(';'))
assert expected==hashlib.sha256((R/'site/evidence.json').read_bytes()).hexdigest()
print(json.dumps({'passed':True,'science_seals':27,'heldout_cases':480,'trace_projections':count,'stratum_rows':288,'independent_decimal_primary':str(mean),'strong_control_tie':True}))
