from read import *
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
fig=plt.figure(figsize=(11,6.7),facecolor='#0d1523')
fig.text(.065,.915,'One patch of sky or both?',fontsize=23,weight='bold',color='white')
fig.text(.065,.858,'Green Bank • G21-07    /    Six alternating scans at 4,199.527 MHz',fontsize=13,color='#beccdc')
for k,scans,on,P,t,rate,step,err in cases():
 if k!='G21-07':continue
 x=np.log(P);x-=np.median(x,axis=1)[:,None]
 x/=np.median(abs(x),axis=1)[:,None]*1.4826
 for i in range(6):
  ax=fig.add_axes([.18,.716-i*.099,.73,.09])
  ax.imshow(x[i*16:(i+1)*16,2048-55:2048+56][:,::-1],extent=[err+step*55.5,err-step*55.5,16,0],aspect='auto',cmap='magma',vmin=-1.5,vmax=6,interpolation='nearest')
  ax.set_xlim(-145,145)
  a=np.arange(16)+.5
  freq=t[16*i:16*i+16]*rate
  for j in [-7,7]:ax.plot(freq+j,a,color='#63f9f6',lw=1,alpha=.95)
  ax.set_yticks([])
  ax.set_xticks(np.arange(-120,121,40));ax.tick_params(labelbottom=i==5,colors='#dce3ee',length=0,pad=7)
  for sp in ax.spines.values():sp.set_visible(False)
  fig.text(.16,.753-i*.099,('C11   target' if on[i]else 'C09   other'),ha='right',va='center',fontsize=11,weight='bold',color='white' if on[i] else '#8fe3dd')
fig.text(.54,.132,'Frequency offset from 4,199.526954 MHz (Hz)',ha='center',fontsize=11,color='#ccd7e4')
fig.text(.065,.065,'Cyan outlines the five-channel test at the published drift. Brighter cells have higher relative power.',color='#eef5fa',fontsize=11)
fig.text(.065,.029,'Breakthrough Listen • Gajjar et al. (2021) • Each strip shows 16 integrations in time order. Gaps between scans omitted.',color='#9aacbf',fontsize=9)
fig.savefig('beam.png',dpi=125)
