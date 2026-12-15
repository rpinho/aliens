"""Plot measured centroid shifts and DR10.1 photometric intervals."""
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
from audit import *
fig,(a,b)=plt.subplots(1,2,figsize=(11,5),gridspec_kw={'width_ratios':[1,1.45]})
fig.subplots_adjust(left=.09,right=.975,bottom=.21,top=.77,wspace=.53)
main='#12324a';blue='#147779';orange='#bb4822'
fig.text(.06,.92,'Where the red light falls',size=19,color=main,weight='bold')
fig.text(.06,.858,'DESI candidate fields   /   Legacy Surveys DR10 imaging and DR10.1 photo-z catalogs',size=10,color=main)
for ax in (a,b):
 ax.tick_params(colors=main,labelsize=9)
 ax.spines[['right','top']].set_visible(False)
 ax.spines[['bottom','left']].set_color('#aab7be')
 ax.set_axisbelow(True)
 ax.grid(axis='x',color='#e6ecef')
q=[q for q in table('offsets') if q['dr']=='10' and q['line']=='8378.4' and q['scale']=='0.85' and q['data']=='image']
xy=np.array([[float(r[k+'_z'])-float(r[k+'_g']) for k in 'EN'] for r in q])*1000.
xy-=np.median(xy[1:],axis=0)
a.set_title('8378 Å field   ·   z minus g',loc='left',color=main,fontsize=11,pad=12)
a.axhline(0,c='#c4d1d8',lw=.9,zorder=0)
a.scatter(*xy[1:].T,facecolor='#8193a1',edgecolor='white',s=27)
a.plot([0,17],[0,115],ls='--',lw=1.5,color=blue)
a.scatter(*xy[0],facecolor=orange,s=63,zorder=5,edgecolor='white')
a.annotate('Target',xy[0],(34,87),fontsize=9,color=orange,weight='bold')
a.text(-76,101,'Toward\nneighbor',fontsize=9,color=blue,va='center')
a.text(-76,-75,'48 controls',fontsize=9,color=main)
a.set(xlim=(-86,86),ylim=(-101,125),aspect='equal',xlabel='East shift (mas)',ylabel='North shift (mas)')
b.set_title('Neighbor and target redshift estimates',loc='left',color=main,fontsize=11,pad=12)
lst=[('8378 Å\n1.26″ N','3973',.67285),('8012 Å\n2.28″ W','292',.59969),('8012 Å\n2.74″ SSW','305',.59969),('7847 Å\non target','2588',.19543)]
for i,(label,obj,z) in enumerate(lst):
 t=next(r for r in table('photoz') if r['OBJID']==obj)
 k='' if obj=='2588' else '_I'
 y=3-i
 value=lambda key:float(t['Z_PHOT_'+key+k])
 for span,lw,color in [('95',1.5,'#86aaaa'),('68',5,blue)]:
  b.plot([value('L'+span),value('U'+span)],[y,y],color=color,lw=lw,solid_capstyle='round')
 b.scatter(value('MEDIAN'),y,s=32,color='white',edgecolor=blue,zorder=3)
 b.plot([z,z],[y-.25,y+.25],color=orange,lw=2.5)
 if obj=='2588':
  b.text(z,.34,'Hα?',color=orange,size=8,ha='center')
  b.plot([1.105,1.105],[y-.25,y+.25],color=orange,lw=2.5,ls='--')
  b.text(1.105,.34,'[O II]?',color=orange,size=8,ha='center')
b.set(yticks=range(3,-1,-1),yticklabels=[t[0] for t in lst],ylim=(-.52,3.48),xlim=(0,1.65),xlabel='Redshift')
fig.text(.06,.045,'Shifts relative to the control median  •  0.85″ weighting',size=8.5,color=main)
fig.text(.51,.045,'Photometric median, 68% and 95%',size=8.5,color=blue)
fig.text(.765,.045,'[O III] at top, alternatives below',size=8.5,color=orange)
fig.savefig('imaging.png',dpi=160,facecolor='white')
