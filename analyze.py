"""Fixed terminal-only primary analysis and stratified paired uncertainty."""
from pathlib import Path
from collections import defaultdict
from math import fsum
import hashlib,json,random,sys
R=Path(__file__).resolve().parent

def percentile(values,p):
 ordered=sorted(values);pos=(len(ordered)-1)*p;lo=int(pos);hi=min(lo+1,len(ordered)-1);return ordered[lo]+(ordered[hi]-ordered[lo])*(pos-lo)

def analyze(out):
 assert json.loads((out/'terminal.json').read_text())['state']=='complete'
 assert json.loads((out/'independent-validation.json').read_text())['passed']
 metrics=json.loads((out/'metrics.json').read_text());choices=json.loads((out/'selection.json').read_text())['choices'];inputs=json.loads((R/'scenario-inputs.json').read_text());cases=[c for c in inputs['cases'] if c['phase']=='evaluation'];assert len(cases)==480
 lookup={(r['case_id'],r['arm'],r['capacity']):r for r in metrics};diffs=[];strata=defaultdict(list);records=[]
 for case in cases:
  chosen=lookup[case['id'],choices['8'],8];control=lookup[case['id'],'community_all',8];difference=chosen['rounds']-control['rounds'];diffs.append(difference);strata[case['stratum']].append(difference)
  records.append({'case_id':case['id'],'stratum':case['stratum'],'selected_arm':choices['8'],'selected_rounds':chosen['rounds'],'community_all_rounds':control['rounds'],'difference':difference})
 assert len(strata)==12 and all(len(v)==40 for v in strata.values())
 rng=random.Random(812716);samples=[]
 for _ in range(10000):samples.append(sum(rng.choice(values) for _,values in sorted(strata.items()) for _ in range(40))/480)
 summaries=[]
 arms=['individual','family_screen','global_bsa','global_tree','community_r1','community_all']
 for capacity in [1,4,8,32]:
  for arm in arms:
   selected=[lookup[c['id'],arm,capacity] for c in cases]
   summaries.append({'capacity':capacity,'arm':arm,'cases':len(selected),'mean_rounds':fsum(r['rounds'] for r in selected)/480,'mean_tests':fsum(r['tests'] for r in selected)/480})
 strong={}
 for arm in ['family_screen','individual']:
  values=[lookup[c['id'],choices['8'],8]['rounds']-lookup[c['id'],arm,8]['rounds'] for c in cases];strong[arm]={'mean_selected_minus_control_rounds':fsum(values)/480}
 return {'primary':{'capacity':8,'cases':480,'selected_arm':choices['8'],'mean_selected_minus_community_all_rounds':fsum(diffs)/480,'paired_stratified_bootstrap95':[percentile(samples,.025),percentile(samples,.975)],'bootstrap_draws':10000,'bootstrap_seed':812716,'better':sum(d<0 for d in diffs),'worse':sum(d>0 for d in diffs),'ties':sum(d==0 for d in diffs),'scope':'SyntheticnoiselessOR,unitduration,barrierscheduler;conditionalfixedmixture,notmeasuredproductionlatency'},'strong_controls':strong,'choices':choices,'evaluation_summary':summaries,'paired_primary_records':records,'metrics_sha256':hashlib.sha256((out/'metrics.json').read_bytes()).hexdigest()}

if __name__=='__main__':
 out=Path(sys.argv[1]);p=out/'analysis.json';assert not p.exists();result=analyze(out);p.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result['primary']))
