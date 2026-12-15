from forecast import *
p=models()
for take in [list(range(6)),[1,2,4,5]]:
 for name in ['early','on']:
  A=np.array(p['cross']['idx'])[take];B=np.array(p[name]['idx'])[take]
  q=np.maximum(0,3-abs(A-B)).sum(axis=1)
  print(take,name,q.tolist(),q.sum(),len(take)*48)
