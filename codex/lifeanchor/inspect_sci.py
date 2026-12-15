from common import *
from scipy.ndimage import gaussian_filter
q=fits.getdata('../data/82174802.sci',ext=1)
print(q.shape,np.percentile(q,[1,50,90,99,99.9,99.99,100]))
a=q.reshape(80,30,80,30).mean((1,3))
n=np.percentile(a,[10,50,70,80,90,95,99,99.5,99.9,100])
print(n)
print('\n'.join(''.join(' .:-=+*#%@'[j]for j in row)for row in np.searchsorted(n,a)[::2,:]))
v=q[1040:1360,1040:1360].reshape(40,8,40,8).mean((1,3))
