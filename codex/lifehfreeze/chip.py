from forecast import *
from hashlib import sha256
def chip():
 rows=read('inputs/centers.csv')
 chips=[]
 for q,m in zip(json.load(open('inputs/raw.json')),rows):
  p=Path('../../lifehseason/private')/q['file']
  assert sha256(p.read_bytes()).hexdigest()==q['sha256'] and m['obs']==q['obs_id']
  with fits.open(p)as h:
   i,j=round(float(m['y'])),round(float(m['x']))
   chips.append(h['IMAGE'].data[i-4:i+5,j-4:j+5])
 np.save('inputs/chips.npy',np.array(chips))
if __name__=='__main__':chip()
