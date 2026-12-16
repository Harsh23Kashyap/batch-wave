"""Prepare all synthetic calibration/evaluation inputs before policy outcomes."""
from pathlib import Path
import hashlib,json,random
R=Path(__file__).resolve().parent
rows=[]
for phase,qs,ps in [('calibration',[.05,.2],[.2,.8]),('evaluation',[.03,.1],[.4,.6,.8])]:
 for families,size in [(200,5),(20,50)]:
  for q in qs:
   for p in ps:
    stratum=f'F{families}-M{size}-q{q}-p{p}'
    for repetition in range(40):
     identity=f'{phase}/{stratum}/{repetition}'
     seed=int.from_bytes(hashlib.sha256(('batch-wave-20261216/'+identity).encode()).digest()[:16],'big');rng=random.Random(seed)
     truth=[]
     for _ in range(families):
      active=rng.random()<q
      truth.extend(int(active and rng.random()<p) for _ in range(size))
     representative_rng=random.Random(seed^0xA17C2B91)
     reps=[f*size+representative_rng.randrange(size) for f in range(families)]
     rows.append({'id':identity,'phase':phase,'stratum':stratum,'F':families,'M':size,'q':q,'p':p,'repetition':repetition,'truth':''.join(map(str,truth)),'representatives':reps})
p=R/'scenario-inputs.json';assert not p.exists();p.write_text(json.dumps({'master_seed_label':'batch-wave-20261216','capacities':[1,4,8,32],'cases':rows},separators=(',',':'))+'\n')
print(json.dumps({'calibration':sum(r['phase']=='calibration' for r in rows),'evaluation':sum(r['phase']=='evaluation' for r in rows),'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'policy_outcomes_computed':False}))
