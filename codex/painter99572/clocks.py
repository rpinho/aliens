"""Figure 10 clock fields checked against archive headers and filenames."""
from pathlib import Path
import csv,json,re,random
def decode(s):
 assert re.fullmatch(r'\d{5}\.\d{5}',s) and 0<=int(s[6:])<86400
 return int(s[:5])+int(s[6:])/86400.
def agree(s,mjd):
 return abs((decode(s)-mjd)*86400)<.001
def tests():
 rng=random.Random(3370);p=q=b=0
 for i in range(4096):
  d=rng.randrange(57000,59000);k=rng.randrange(1,86400)
  s='%05d.%05d'%(d,k)
  truth=(d*86400+k)/86400
  p+=agree(s,truth);q+=agree(s,float(s));b+=agree(s,(d*86400+(k+rng.randrange(1,86400))%86400)/86400)
 assert (p,q,b)==(4096,0,0)
 assert agree('57517.08789',57517+8789/86400) and agree('57517.00000',57517.)
 print('Injected, decimal, shuffled',p,q,b)
def check():
 tests()
 rows=json.loads(Path('clocks.json').read_text());a=[]
 assert len({d['target']for d in rows})==6
 for d in rows:
  r=d['snapshot'];h=r['header'];s=d['stamp'];v=h['tstart']
  assert h['source_name'].upper()==r['target']==d['target']
  assert ('GUPPI_'+s.replace('.','_')+'_'+r['target']+'_') in r['url'].upper()
  assert agree(s,v) and abs(v-r['mjd'])*86400.<1.01
  a.append([d['target'],s,d['drift'],r['id'],v,round((v-float(s))*86400.,3)])
 assert min(a,key=lambda v:v[-1])[-1]==1195.304 and max(a,key=lambda v:v[-1])[-1]==11417.336
 with open('clocks.csv','w')as f:
  w=csv.writer(f,lineterminator='\n');w.writerow(['target','fig10_label','drift_Hz_per_s','GBT_id','header_mjd','header_minus_literal_s']);w.writerows(a)
if __name__=='__main__':check()
