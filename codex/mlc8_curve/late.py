from evaluate import *
def pack(cache):
 data=[];headers=[]
 for j in range(6):
  src=Path(cache)/str(72355+2*j);h=json.loads(src.with_suffix('.json').read_text());headers.append(h)
  data.append(np.load(src.with_suffix('.npy'),allow_pickle=False))
 Path('headers.json').write_text(json.dumps(headers,indent=1));np.savez_compressed('late.npz',y=np.stack(data))
def run():
 hs=json.load(open('headers.json'));data=np.load('late.npz',allow_pickle=False)['y'];assert data.shape==(6,16,16384) and len(hs)==6 and np.isfinite(data).all()
 for j,(h,y) in enumerate(zip(hs,data)):
  assert h['id']==72355+2*j and hashlib.sha256(y.tobytes()).hexdigest()==h['sha']
  assert abs((h['header']['tstart']-57543)*86400-seconds[9+j])<.001 and h['header']['tsamp']==ts
  assert h['header']['foff']==-2.835503418452676e-6 and h['header']['fch1']==1926.26953125
 f=json.load(open('forecast.json'));assert f==forecasts()
 with open('late.csv','w')as file:
  w=csv.writer(file);w.writerow('model width median positive_rows positive_scans freq_ge row_ge scan_ge all_gates'.split())
  for model,v in f.items():
   for width in [3,1,5]:
    scores=evidence(smooth(data.astype(float),width),np.array(v['channels'])+8192,9707,6000)
    assert v['gate'];w.writerow([model,width,*scores]);print(model,width,scores)
if __name__=='__main__':
 if len(sys.argv)>1:pack(sys.argv[1])
 run()
