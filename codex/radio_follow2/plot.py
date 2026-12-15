import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.ticker import MultipleLocator
from pathlib import Path
import json,numpy as np
from audit import h,P
import track
def plot():
 data=np.load('slices.npz');result=json.loads(Path('results.json').read_text())
 plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.right':False,'axes.spines.top':False,'axes.spines.left':False,'axes.spines.bottom':False,'text.color':'#162632','xtick.color':'#435865','ytick.color':'#435865'})
 fig=plt.figure(figsize=(12,7.5),dpi=155,facecolor='#f8f6f1')
 fig.text(.055,.929,'Which observation did the paper show?',fontsize=22,weight='bold')
 fig.text(.055,.885,'Parkes / Murriyang      •      HIP 113368      •      3,427.507728 MHz      •      2017',fontsize=11,color='#466572')
 cmap=LinearSegmentedColormap.from_list('crest',['#091928','#193a53','#36878a','#ccdc92','#ffe381','#fcfaf2'])
 for j,(i,day,rec)in enumerate([(31,'24 June','june'),(48,'16 July','july')]):
  b=.105+.307*j
  ax=fig.add_axes([b,.246,.276,.552]);ax.set_facecolor('#f8f6f1')
  z=track.normalize(np.stack([data[f'p{k}_16'] for k in range(i,i+6)]))
  df=h[i]['header']['foff']*1e6
  f0=h[i]['header']['fch1']*1e6
  center=f0+df*round((P-f0)/df)-P
  t=np.array([h[k]['header']['tstart']for k in range(i,i+6)])
  start=(t-t[0])*1440; dur=16*h[i]['header']['tsamp']/60
  for k,r in enumerate(start):
   im=ax.imshow(z[k,:,4096-54:4096+55],aspect='auto',extent=(center-54.5*df,center+54.5*df,r+dur,r),interpolation='nearest',vmin=-1.5,vmax=6,cmap=cmap)
  ax.set(xlim=(-150,150),ylim=(start[-1]+dur,0))
  ax.set_yticks(start+dur/2,['ON','OFF']*3 if not j else ['']*6)
  ax.set_xticks([-100,-50,0,50,100]);ax.tick_params(length=0,pad=7)
  ax.set_title(day,loc='left',weight='bold',pad=10,fontsize=13)
  ax.set_xlabel('Frequency offset (Hz)',labelpad=7)
  ax.text(1,1.03,str(result[rec]['slopeHzS'])+' Hz/s',ha='right',transform=ax.transAxes,color='#466572')
 ax=fig.add_axes([.748,.246,.2,.552]);ax.set_facecolor('#f8f6f1')
 ax.axvline(0,c='#9bb2b5',lw=1)
 ax.set_title('Noise match to paper',loc='left',weight='bold',pad=10,fontsize=12)
 for k in range(6):
  for rec,col,shift in [('june','#7e527d',-.08),('july','#12867c',.08)]:
   a=result[rec]['masked'][k]
   ax.scatter([a],[k+shift],s=45,color=col,zorder=3)
  ax.plot([-.16,1.1],[k+.5,k+.5],lw=.8,c='#d6d8cf')
 ax.set(xlim=(-.17,1.12),ylim=(5.5,-.5))
 ax.set_yticks([]);ax.set_xticks([0,.5,1]);ax.tick_params(length=0,pad=7)
 ax.set_xlabel('Correlation',labelpad=7)
 ax.text(.21,.935,'Jun',transform=ax.transAxes,color='#7e527d',weight='bold')
 ax.text(.64,.935,'Jul',transform=ax.transAxes,color='#12867c',weight='bold')
 ax=fig.add_axes([.104,.115,.18,.016])
 cb=fig.colorbar(im,cax=ax,orientation='horizontal',ticks=[-1,0,2,4,6])
 cb.outline.set_visible(False);cb.ax.tick_params(length=0,labelsize=8)
 fig.text(.301,.117,'Relative power, robust σ',fontsize=9)
 fig.text(.537,.117,'Each strip spans 292 s. White gaps mark time between scans.',fontsize=9)
 fig.text(.055,.036,'Breakthrough Listen public archive   /   Price et al. (2020), Fig. 9a   /   Independent follow-up to P20-09',fontsize=9,color='#55727c')
 fig.savefig('parkes.png',dpi=155)
if __name__=='__main__':plot()
