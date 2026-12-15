from center import *
import time,sys
def control(b,extract):
 if extract:stamps(b)
 reduce(b)
 D=months(b)
 print('controls',b,len(D),np.percentile([q[3]for q in D],[0,20,50,80,100]),flush=True)
if __name__=='__main__':
 for b in [2,1]:
  while not Path(f'images{b}.json').exists():time.sleep(3)
  control(b,'--extract'in sys.argv)
