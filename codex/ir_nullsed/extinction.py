from dust_extinction.parameter_averages import G23
from astropy import units as u
import numpy as np
w=np.arange(300,5101)*.001
rv=[2.3,3.1,4.,5.,5.6]
a=np.array([G23(Rv=r)(w*u.micron) for r in rv])
np.savetxt('g23.csv',np.column_stack([w,a.T]),delimiter=',',header='um,'+','.join(map(str,rv)),fmt='%.10g')
