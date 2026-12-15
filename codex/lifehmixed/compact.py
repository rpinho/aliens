"""Optional metadata rebuild directly from prior primary frame bundles."""
from core import *
for tag in ['field','object']:
 z=np.load('../../ir_chromatic/deliver/'+tag+'.npz')
 keys=z['keys'];m=z['meta']
 save('d/'+tag+'_wavelength',[dict(source=keys[int(row[1])],frame=int(row[0]),detector=int(row[8]),wave=row[4],mjd=row[7])for row in m])
