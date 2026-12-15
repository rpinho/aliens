from motion import *
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib as mpl
ink='#102e3a';teal='#007878';gold='#aa5b21';paper='#fffdfa';gray='#506475'
mpl.rcParams.update({'font.family':'DejaVu Sans','axes.spines.top':False,'axes.spines.right':False,'axes.edgecolor':'#99a8b0','axes.facecolor':paper,'text.color':ink,'axes.labelcolor':ink,'xtick.color':ink,'ytick.color':ink})
fig=plt.figure(figsize=(11,7.5),facecolor=paper)
fig.text(.085,.918,'The infrared light moves with the star',fontsize=23,fontweight='bold')
fig.text(.085,.862,'Hestia-2    /    17 measurements at 4.6 μm    /    2010–2020',color=gray,fontsize=14)
ax=fig.add_axes([.104,.247,.67,.54])
rr=[r for r in read('fitted') if r['band']=='2' and r['model']=='comoving']
x=np.array([float(r['year']) for r in rr]);y=np.array([float(r['residual']) for r in rr])
mask=np.array([bool(int(r['forward'])) for r in rr])
stars,d,ids=get();v=np.linalg.norm(pm(stars[STAR]))
star=v*(x-x.mean())/1000
obs=y/1000+star
ax.axhline(0,color='#d9e0e2',lw=.8)
ax.plot(x,star,c=teal,lw=2.4,zorder=3)
ax.plot(x,star/2,'--',c=gold,lw=2)
for m,k in [(mask,'o'),(~mask,'D')]:
 ax.scatter(x[m],obs[m],marker=k,s=60,c=ink,edgecolor='white',lw=1.15,zorder=5)
ax.tick_params(labelsize=11)
ax.set_ylabel('Position along Gaia’s track (arcsec)',fontsize=12,labelpad=10)
ax.set_xlim(2009.7,2021);ax.set_ylim(-.79,.6);ax.set_xticks([2010,2012,2014,2016,2018,2020])
ax.text(2021.24,star[-1],'Star alone',color=teal,fontsize=12,weight='bold',va='center')
ax.text(2021.24,star[-1]/2,'Half stationary\nbackground light',color=gold,fontsize=12,weight='bold',va='center')
ax.text(2011.9,.31,'Infrared centroid',fontsize=12,fontweight='bold',color=ink)
ax.text(2011.9,.225,'1.12″ along the track in 10.5 years',color=ink,fontsize=11)
ax.text(2011.9,.14,'Gaia predicted 1.10″ for the star.',color=ink,fontsize=11)
fig.text(.085,.128,'Points show unWISE W2 positions corrected with nearby Gaia stars. Circles and diamonds mark opposite\nscan directions. Each direction is centered separately. The dashed line assumes a constant flux ratio.',fontsize=10.5,color=gray)
fig.text(.085,.052,'Data    /    Meisner et al. (2023), unWISE Time-Domain Catalog, NASA/IPAC IRSA    •    ESA/Gaia/DPAC',fontsize=9.5,color=gray)
fig.savefig('motion.png',dpi=175)
