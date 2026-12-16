"""All256authored eight-component states, plus hand-counted boundaries."""
from pathlib import Path
from itertools import product
import json
from policies import ARMS,execute,rounds
families=[(0,1,2,3),(4,5,6,7)];reps=[0,4];checks=0
for truth in product((False,True),repeat=8):
 for arm in ARMS:
  trace=execute(arm,families,reps,truth);assert trace['predictions']==list(truth)
  for batch in trace['batches']:
   for pool,result in zip(batch['queries'],batch['outcomes']):assert result==bool(set(pool)&{i for i,x in enumerate(truth) if x})
  values=[rounds(trace,c) for c in [1,4,8,32]];assert values==sorted(values,reverse=True)
  assert rounds(trace,1)==trace['tests'];checks+=1
negative={arm:execute(arm,families,reps,[False]*8)['tests'] for arm in ARMS}
positive={arm:execute(arm,families,reps,[True]*8)['tests'] for arm in ARMS}
assert negative=={'individual':8,'family_screen':2,'global_bsa':1,'global_tree':1,'community_r1':2,'community_all':2},negative
assert positive=={'individual':8,'family_screen':10,'global_bsa':15,'global_tree':15,'community_r1':11,'community_all':11},positive
assert rounds(execute('individual',families,reps,[True]*8),4)==2
assert rounds(execute('family_screen',families,reps,[True]*8),4)==3
out={'passed':True,'authored_truth_vectors':256,'policy_decoding_checks':checks,'hand_negative_test_counts':negative,'hand_positive_test_counts':positive,'workload_outcomes_computed':False,'scope':'Authored exhaustive preflight only, not the prospective workload.'}
Path('qa/policy-fixtures.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
