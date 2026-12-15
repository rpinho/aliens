"""Plot normalized opposite-side aperture contrast against matched controls."""
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
from measure import *
fig,axes=plt.subplots(1,4,figsize=(11,4.35),sharey=True)
fig.subplots_adjust(left=.085,right=.98,top=.73,bottom=.24,wspace=.22)
ink='#12324a';teal='#147779';clay='#bb4822'
fig.text(.04,.91,'The northern excess appears in a second telescope',weight='bold',size=17,color=ink)
fig.text(.04,.823,'OmegaCAM on the VLT Survey Telescope   /   KiDS DR5   /   8378 Å field',size=10,color=ink)
for ax,(band,title) in zip(axes, [('r','r  ·  Jul 2014'),('i1','i  ·  Mar 2014'),('i2','i  ·  Aug 2018'),('g','g  ·  Jul 2015')]):
 x,*_=sweep(band);x=x*100
 ang=np.arange(-180,181,10)
 v=x[np.mod(ang//10,36)]
 ax.fill_between(ang,v[:,1:].min(axis=1),v[:,1:].max(axis=1),color='#dce5eb')
 ax.axvline(0,c=teal,ls='--',lw=1.1);ax.axhline(0,c='#8599ad',lw=.8)
 ax.plot(ang,v[:,0],lw=2,c=clay);ax.scatter(0,x[0,0],color=clay,edgecolor='white',zorder=5,s=45)
 ax.spines[['right','top']].set_visible(False);ax.spines[['left','bottom']].set_color('#abb5c0')
 ax.set(xlim=(-180,180),ylim=(-16,16),xticks=[-150,0,150]);ax.tick_params(colors=ink,labelsize=9)
 ax.set_title(title,loc='left',fontsize=11,color=ink)
axes[0].set_ylabel('Opposite-side difference (% of core)',color=ink,fontsize=10)
fig.text(.5,.118,'Rotation from the proposed neighbor direction (degrees)',fontsize=10,ha='center',color=ink)
fig.text(.08,.025,'8378 Å pair',color=clay,fontsize=9)
fig.text(.30,.025,'Dashed line at the predicted direction',color=teal,fontsize=9)
fig.text(.65,.025,'Shaded range of 28 isolated controls',color='#4e6782',fontsize=9)
fig.savefig('directions.png',dpi=145,facecolor='white')
