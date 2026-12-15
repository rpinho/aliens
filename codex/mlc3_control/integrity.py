from forecast import *
def check():
 x,_=load()
 c0=202660977
 t=json.load(open('prior.json'))['cadences'][0]['T4']
 rows=[]
 for r in sorted(t,key=lambda q:q['scan']):
  n=int(r['scan'].split('.gpuspec')[0][-4:])
  channel=round((1926.26953125-r['f_found'])*1e6/abs(df))
  predicted=1926269531.25+df*channel
  assert abs(predicted-r['f_found']*1e6)<1.e-5
  rows.append(dict(scan=n,channel=channel,center_hz=predicted,target=r['target'],reported_snr=r['snr']))
 assert np.array_equal(np.array([r['channel']for r in rows]),c0-x[np.r_[0:6,9:15]])
 print(json.dumps(rows,indent=1))
if __name__=='__main__':check()
