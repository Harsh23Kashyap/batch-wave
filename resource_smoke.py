"""Large authored boundaries only; no prepared workload cases are used."""
from pathlib import Path
import json,time
from policies import ARMS,execute,rounds
start=time.monotonic();checks=0;largest=0
families=[tuple(range(i*5,(i+1)*5)) for i in range(200)];reps=[f[0] for f in families]
for truth in ([False]*1000,[True]*1000,[i%2==0 for i in range(1000)]):
 for arm in ARMS:
  t=execute(arm,families,reps,truth);assert t['predictions']==truth
  assert rounds(t,1)==t['tests'];assert rounds(t,8)<=rounds(t,4)
  largest=max(largest,len(json.dumps(t)));checks+=1
out={'passed':True,'authored_large_traces':checks,'components_each':1000,'elapsed_seconds':time.monotonic()-start,'largest_trace_json_bytes':largest,'prepared_workload_cases_read':False,'scope':'Bounded CPU smoke, not full workload completion.'}
Path('qa/resource-smoke.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
