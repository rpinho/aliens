import matplotlib.pyplot as plt
from matplotlib.patches import Circle
from projection import *
fig,(ax,bx)=plt.subplots(1,2,figsize=(10.5,5.4),gridspec_kw={'width_ratios':[1,1.1]})
fig.subplots_adjust(left=.09,right=.98,top=.8,bottom=.17,wspace=.32)
ink='#10263d'; blue='#226497'; amber='#ae4906'; light='#bac9d4'
fig.patch.set_facecolor('white')
fig.text(.055,.925,'Hestia-2   /   Where would the 12 μm light be in 2027?',size=19,weight='bold',color=ink)
fig.text(.056,.866,'Measured offsets in 2010 and a predicted sky map for January 2027',size=12,color=ink)
for a in ax,bx:
 a.set_aspect('equal')
 a.spines[['right','top']].set_visible(False)
 a.spines[['left','bottom']].set_color(light)
 a.tick_params(colors=ink,labelsize=9)
 a.set_xlabel('East offset (arcsec)',color=ink); a.set_ylabel('North offset (arcsec)',color=ink)
 a.axhline(0,color='#dfe7eb',zorder=-2);a.axvline(0,color='#dfe7eb',zorder=-2)
ax.set_xlim(.54,-.54);ax.set_ylim(-.54,.54)
ax.add_patch(Circle((0,0),float(r['p95']),facecolor='#eaf3f9',edgecolor=blue,lw=1,ls='--',zorder=-3))
for u in read('residuals'):
 if u['band']=='3' and u['free']=='0' and u['anchor']=='ga' and u['matched']=='0' and u['name']!='J025411.56+055258.2':ax.scatter(float(u['east']),float(u['north']),s=16,c=blue)
ax.scatter(*off,s=105,c=amber,marker='D',edgecolor='white',zorder=5)
ax.annotate('Hestia-2', xy=off,xytext=(.48,-.32),c=amber,weight='bold',arrowprops=dict(arrowstyle='-',color=amber,lw=1.2))
ax.text(.48,.44,'34 reference sources',c=blue,weight='bold')
ax.text(.48,-.46,'Dashed circle = 95th percentile',c=blue,size=9)
bx.set_xlim(1.61,-.95);bx.set_ylim(-2.12,.44)
p=(fixed-star)*den
v=(future-star)*den
bx.annotate('',xy=v,xytext=(0,0),arrowprops=dict(arrowstyle='->',color=blue,lw=1.5))
bx.add_patch(Circle(p,.39/2,facecolor='#fff0e1',edgecolor=amber))
bx.add_patch(Circle(v,.39/2,facecolor='#eaf3f9',edgecolor=blue))
bx.scatter(*p,s=36,color=amber);bx.scatter(*v,s=90,marker='*',color=blue)
bx.text(1.54,.06,'If stationary',color=amber,weight='bold')
bx.text(.35,-1.68,'If with star',color=blue,weight='bold')
bx.text(.22,-.91,'1.70″ apart',color=ink,size=11)
bx.text(1.54,-2.035,'Circles show MIRI 11.3 μm image width',color=ink,size=9)
fig.text(.055,.018,'Left, differences from Gaia. Right, offsets from the 2010 star. The right panel is a forecast, with no Webb image in hand.',color=ink,size=9)
fig.savefig('sky.png',dpi=170)
