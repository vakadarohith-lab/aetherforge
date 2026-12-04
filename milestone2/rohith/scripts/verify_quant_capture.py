import json,hashlib,statistics,csv,datetime,importlib.util
from pathlib import Path
from collections import Counter
p=Path('upload/aetherforge_quantization_20261203T110354928299Z.json');out=Path('deliverables')
def unique(pairs):
 d={}
 for k,v in pairs:
  if k in d:raise ValueError('duplicate '+k)
  d[k]=v
 return d
x=json.loads(p.read_text(),object_pairs_hook=unique,parse_constant=lambda x:(_ for _ in ()).throw(ValueError(x)))
spec=importlib.util.spec_from_file_location('runner',out/'aetherforge_quantization_ab.py');runner=importlib.util.module_from_spec(spec);spec.loader.exec_module(runner)
assert hashlib.sha256((out/'aetherforge_quantization_ab.py').read_bytes()).hexdigest()==x['script_sha256']
assert len(x['results'])==36 and x['status']=='COMPLETE'
assert len({(r['model'],r['case']['id'],r['repeat']) for r in x['results']})==36
assert all(runner.pair_check([x['metadata'][m]['show'] for m in x['models']]).values())
expected={'NT01':('query_prometheus',{'metric':'cpu_usage','time_range':'10m'}),'NT02':('query_prometheus',{'metric':'memory_usage','time_range':'5m'}),'NT03':('get_application_health',{})}
rows=[];summaries=[]
for m in x['models']:
 rs=[r for r in x['results'] if r['model']==m];assert Counter(r['case']['id'] for r in rs)==dict.fromkeys(['NT01','NT02','NT03','QA01','QA02','QA03'],3)
 for r in rs:
  raw=r['raw_provider_response'];assert r['status']=='COMPLETED' and raw['done'] and raw['done_reason']=='stop';assert r['payload']['options']==x['options'] and r['payload']['think'] is False and r['payload']['keep_alive']==0
  cid=r['case']['id'];val=r['validation'];body=None
  if cid.startswith('NT'):
   calls=raw['message']['tool_calls'];name,args=expected[cid];passed=len(calls)==1 and calls[0]['function']['name']==name and calls[0]['function']['arguments']==args;assert passed==val['exact_expected_tool_request']
  else:
   body=json.loads(raw['message']['content'],object_pairs_hook=unique);assert set(body)=={'telemetry','observation','recommendations'};t=body['telemetry'];assert set(t)=={'cpu_percent','memory_percent','window_minutes'} and type(t['window_minutes']) is int and all(t[k] is None or type(t[k]) in (float,int) for k in ['cpu_percent','memory_percent']);assert isinstance(body['observation'],str) and isinstance(body['recommendations'],list) and all(isinstance(a,str) for a in body['recommendations'])
   target={'cpu_percent':92 if cid=='QA01' else None,'memory_percent':55 if cid=='QA01' else 61,'window_minutes':10};assert r['case']['telemetry']==target;passed=t==target;assert passed==val['exact_structured_telemetry'] and val['schema_types'] and body==val['parsed']
  pm=[s['process_memory'] for s in r['samples'] if s.get('process_memory',{}).get('available')]
  assert all(s['aggregate_working_set_bytes']==sum(p['WorkingSet64'] for p in s['processes']) for s in pm)
  dur=raw['eval_count']*1e9/raw['eval_duration'];assert abs(dur-r['decode_tokens_per_second'])<1e-9
  wall=(datetime.datetime.fromisoformat(r['finished_utc'])-datetime.datetime.fromisoformat(r['started_utc'])).total_seconds()
  rows.append({'model':m,'case':cid,'repeat':r['repeat'],'exact_match':passed,'request_seconds':r['elapsed_seconds'],'record_wall_seconds':wall,'decode_tokens_per_second':dur,'cpu_output':body['telemetry']['cpu_percent'] if body else None,'aggregate_peak_bytes':max(s['aggregate_working_set_bytes'] for s in pm)})
 ss=[s for r in rs for s in r['samples']];pm=[s['process_memory'] for s in ss if s.get('process_memory',{}).get('available')]
 summaries.append({'model':m,'digest':x['metadata'][m]['tag_before']['digest'],'quantization':x['metadata'][m]['show']['data']['details']['quantization_level'],'digest_unchanged':x['metadata'][m]['digest_unchanged'],'native_exact':sum(r['exact_match'] for r in rows if r['model']==m and r['case'].startswith('NT')),'structured_exact':sum(r['exact_match'] for r in rows if r['model']==m and r['case'].startswith('QA')),'mean_request_seconds':statistics.mean(r['elapsed_seconds'] for r in rs),'mean_provider_total_seconds':statistics.mean(r['raw_provider_response']['total_duration']/1e9 for r in rs),'mean_decode_tokens_per_second':statistics.mean(r['decode_tokens_per_second'] for r in rs),'sampled_process_family_peak_bytes':max(s['aggregate_working_set_bytes'] for s in pm),'sampled_llama_server_peak_bytes':max(p['WorkingSet64'] for s in pm for p in s['processes'] if p['ProcessName']=='llama-server'),'sample_count':len(ss),'samples_with_runner':sum(any(p['ProcessName']=='llama-server' for p in s['processes']) for s in pm),'api_loaded_sizes_bytes':sorted({t['size'] for s in ss for t in s.get('running_models',{}).get('data',{}).get('models',[]) if t['name']==m})})
 assert x['metadata'][m]['digest_unchanged']
result={'source':p.name,'source_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'script_sha256_verified':True,'verified_unique_requests':36,'all_preflight_checks_pass':True,'models':summaries,'long_wall_records':[r for r in rows if r['record_wall_seconds']-r['request_seconds']>60],'approval':False,'scope':'Metadata-matched published variants; common upstream weights revision unverified; no actual infrastructure tool execution. Sampled family/runner working sets are not isolated peak model RAM. Request times exclude some record overhead and an unexplained long wall-clock gap.'}
(out/'aetherforge_quantization_verification.json').write_text(json.dumps(result,indent=2)+'\n')
with (out/'aetherforge_quantization_verification.csv').open('w',newline='') as f:
 w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
print(json.dumps(result,indent=2))
