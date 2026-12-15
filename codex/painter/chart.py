import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib as mpl
from physical import *
from broad import load_norm
from matplotlib.ticker import MultipleLocator
ink='#182940';teal='#00766f';orange='#a34719';paper='#fcfaf7';gray='#52667b'
mpl.rcParams.update({'font.family':'DejaVu Sans','axes.spines.top':False,'axes.spines.right':False,'axes.edgecolor':'#718192','axes.facecolor':paper,'text.color':ink,'axes.labelcolor':ink,'xtick.color':ink,'ytick.color':ink})
fig=plt.figure(figsize=(12,8.4),facecolor=paper)
fig.text(.066,.928,'A radio line when the telescope looked away',fontsize=23,weight='bold')
fig.text(.066,.88,'Green Bank   /   15 April 2017   /   HIP 116215   /   P24-06',color=gray,fontsize=13)
ff={i:search(i) for i in (38,40,42)}
cmap=mpl.colors.LinearSegmentedColormap.from_list('tone',['#080f24','#213958','#219796','#9de5c1','#fff3aa'])
for n,i in enumerate((38,39,40,41,42,43)):
 x=.066+.148*n
 ax=fig.add_axes([x,.555,.135,.226]);on=not i%2
 y=ff[i][1]+t[i]*ff[i][2] if on else predicted(i,ff)
 center0=center(i,y)
 vals=z[i][np.arange(16)[:,None],center0[:,None]-np.arange(-17,18)]
 im=ax.imshow(vals,cmap=cmap,vmin=-2,vmax=6,interpolation='none',aspect='auto',extent=(-17.5*abs(df),17.5*abs(df),16,0))
 ax.set_xticks([-30,0,30]);ax.tick_params(labelsize=9,pad=4)
 if not n:ax.set_yticks([.5,7.5,15.5],[1,8,16]);ax.set_ylabel('Integration')
 else:ax.set_yticks([])
 ax.set_title('Star' if on else 'Off by %.2f°'%separation(38,i),color=teal if on else orange,fontweight='bold',size=12,pad=9)
 ax.text(.5,1.22,'SCAN '+str(i),color=gray,transform=ax.transAxes,ha='center',fontsize=9)
 ax.plot(0,-.12,marker='v',color=ink,ms=5,clip_on=False)
fig.text(.5,.493,'Frequency difference from the fitted (star) or predicted (off) line, Hz',ha='center',fontsize=11)
fig.text(.066,.442,'How often did shifted tracks have at least as much power?',fontsize=15,weight='bold')
for n,i in enumerate((39,41,43)):
 x=.066+.296*n;ax=fig.add_axes([x,.191,.258,.165])
 a=load_norm(i).sum(axis=(0,2))/np.sqrt(48)
 bg=np.delete(a,2048);r=sum(bg>=a[2048])
 ax.hist(bg,bins=np.arange(-4,7.05,.2),color='#93b6bd')
 ax.axvline(a[2048],lw=2,color=orange)
 ax.set_xlim(-4.25,7.25);ax.set_yticks([]);ax.set_xticks([-4,-2,0,2,4,6]);ax.tick_params(labelsize=9)
 ax.set_title('Scan %s    •    %s / 4,096'%(i,format(r,',')),loc='left',size=12,pad=9,fontweight='bold')
fig.text(.5,.122,'Track score    •    orange marks the predicted frequency',ha='center',fontsize=11,color=orange)
fig.text(.066,.037,'Top panels use one color scale across all scans. Yellow indicates stronger power. Each row covers 18.25 seconds.\nBars show frequency comparisons in the same spectra. These are exploratory checks. Data from Breakthrough Listen.',fontsize=10.5,color=gray)
fig.savefig('offtrack.png',dpi=160)
