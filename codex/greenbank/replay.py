import diagnostics as d,validate,geometry,blind,numpy as np,csv
def rows(name):
 with open(name+'.csv') as f:return list(csv.DictReader(f))
def run():
 for s in rows('pointings'):
  i=int(s['scan'])
  assert s['name']==d.arc[i]['target'] and abs(float(s['ts'])-d.d[i]['mjd'])<1e-8
  assert abs(15*float(s['src_raj'])-d.arc[i]['ra'])<1.e-6 and abs(float(s['src_dej'])-d.arc[i]['decl'])<1.e-6
  assert abs(float(s['df'])*1e6-d.df)<1.e-6
 d.run();blind.run();geometry.run()
 old=d.t
 validate.run()
 d.t=old
 v=rows('validation')
 for sample in ['initial','withheld','all']:
  r,=[q for q in v if q['phase']==sample and q['scan']=='joint' and q['width']=='3']
  print(sample,'3-channel score',round(float(r['score']),3),'n_ge',r['n_ge'],'of',r['n'])
  if sample=='withheld':
   passed=float(r['score'])>3 and int(r['n_ge'])<=11 and sum(float(q['score'])>0 for q in v if q['phase']==sample and q['scan']!='joint' and q['width']=='3')>=2
   assert not passed
   print('withheld gate passed?',passed)
if __name__=='__main__':run()
