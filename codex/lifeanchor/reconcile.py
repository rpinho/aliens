from times import *
def reconcile():
 all=load()
 a=list(csv.DictReader(open('b2.csv')))
 obs=np.array([r['mid'] for r in all]);b=np.array([float(r['mid'])for r in a])
 z=[]
 for row,t in zip(a,b):
  j=np.argmin(abs(obs-t));k=abs(obs-t)<.5*50/1440
  z.append(dict(**row,nearest_min=abs(obs[j]-t)*1440,site=all[j]['SITEID'],cam=all[j]['camera'],n=sum(k),expected=.011*model(t-T)))
 write('reconcile.csv',z)
if __name__=='__main__':reconcile()
