from calibrate import *
def main():
 assert gate(False) and gate(True)
 target=read('target_reference.csv')
 z=process(target,True);table=[]
 for row in read('gates_1.csv'):
  method,band=row['method'],row['band']
  q=z[method,band]
  assert np.isfinite(q['value'][0]) and q['peak'][0]<.9
  table.append(dict(method=method,band=band,t=q['t'],raw_zp=q['mag'][0],corrected=q['value'][0]-float(row['center']),err=q['err'][0],sep=q['sep'][0],peak=q['peak'][0],c=q['coeff'],zp=q['magzp_rms']))
 write('measure.csv',table)
if __name__=='__main__':main()
