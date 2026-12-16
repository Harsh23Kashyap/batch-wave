"""Full-shaped authored fixture for terminal verifier and bootstrap analysis."""
from pathlib import Path
import gzip,hashlib,json,shutil,subprocess,sys,tempfile
R=Path(__file__).resolve().parent
arms=['individual','family_screen','global_bsa','global_tree','community_r1','community_all'];capacities=[1,4,8,32]
with tempfile.TemporaryDirectory() as name:
 root=Path(name);out=root/'out';out.mkdir();cases=[];metrics=[]
 for phase,count in [('calibration',320),('evaluation',480)]:
  with gzip.open(out/f'{phase}-traces.jsonl.gz','wt') as f:
   for i in range(count):
    identity=f'{phase}/{i}';stratum=f's{i//40}';cases.append({'id':identity,'phase':phase,'stratum':stratum,'truth':'00000000'})
    for arm in arms:
     if arm=='individual':batches=[{'queries':[[j] for j in range(8)],'outcomes':[False]*8}]
     elif arm=='family_screen':batches=[{'queries':[[0,1,2,3],[4,5,6,7]],'outcomes':[False]*2}]
     elif arm in ('global_bsa','global_tree'):batches=[{'queries':[list(range(8))],'outcomes':[False]}]
     else:batches=[{'queries':[[0,4]],'outcomes':[False]},{'queries':[list(range(8))],'outcomes':[False]}]
     tests=sum(len(b['queries']) for b in batches);f.write(json.dumps({'case_id':identity,'arm':arm,'batches':batches,'predictions':[False]*8,'tests':tests})+'\n')
     for capacity in capacities:metrics.append({'case_id':identity,'phase':phase,'stratum':stratum,'arm':arm,'capacity':capacity,'tests':tests,'rounds':sum((len(b['queries'])+capacity-1)//capacity for b in batches),'decoded_all':True})
 (root/'scenario-inputs.json').write_text(json.dumps({'capacities':capacities,'cases':cases}));(out/'metrics.json').write_text(json.dumps(metrics));(out/'calibration-metrics.json').write_text(json.dumps([r for r in metrics if r['phase']=='calibration']))
 selection={'choices':{str(c):'global_bsa' for c in capacities},'evaluation_policy_traces_executed_at_selection':False,'calibration_metrics_sha256':hashlib.sha256((out/'calibration-metrics.json').read_bytes()).hexdigest(),'calibration_trace_sha256':hashlib.sha256((out/'calibration-traces.jsonl.gz').read_bytes()).hexdigest()};(out/'selection.json').write_text(json.dumps(selection))
 terminal={'state':'complete','files':{n:hashlib.sha256((out/n).read_bytes()).hexdigest() for n in ['calibration-traces.jsonl.gz','evaluation-traces.jsonl.gz','metrics.json','calibration-metrics.json','selection.json']}};(out/'terminal.json').write_text(json.dumps(terminal))
 for script in ['verify_traces.py','analyze.py']:shutil.copy2(R/script,root/script)
 v=subprocess.run([sys.executable,str(root/'verify_traces.py'),str(out)],capture_output=True,text=True);assert v.returncode==0,v.stderr
 a=subprocess.run([sys.executable,str(root/'analyze.py'),str(out)],capture_output=True,text=True);assert a.returncode==0,a.stderr
 analysis=json.loads((out/'analysis.json').read_text());assert analysis['primary']['mean_selected_minus_community_all_rounds']==-1 and analysis['primary']['paired_stratified_bootstrap95']==[-1,-1]
 assert all(x['mean_selected_minus_control_rounds']==0 for x in analysis['strong_controls'].values())
 with gzip.open(out/'evaluation-traces.jsonl.gz','rt') as f:lines=f.readlines()
 first=json.loads(lines[0]);first['batches'][0]['outcomes'][0]=True;lines[0]=json.dumps(first)+'\n'
 with gzip.open(out/'evaluation-traces.jsonl.gz','wt') as f:f.writelines(lines)
 terminal['files']['evaluation-traces.jsonl.gz']=hashlib.sha256((out/'evaluation-traces.jsonl.gz').read_bytes()).hexdigest();(out/'terminal.json').write_text(json.dumps(terminal))
 bad=subprocess.run([sys.executable,str(root/'verify_traces.py'),str(out)],capture_output=True,text=True);assert bad.returncode!=0
 receipt={'passed':True,'authored_cases':800,'authored_policy_traces':4800,'authored_metric_rows':19200,'known_primary_minus1_and_interval_minus1_checked':True,'wrong_OR_rehashed_trace_rejected':True,'prepared_workload_inputs_or_outcomes_used':False}
Path('qa/analysis-fixture.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt))
