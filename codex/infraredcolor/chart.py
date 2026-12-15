import matplotlib.pyplot as plt
from color import *
ink='#122f45';blue='#146980';amber='#b64917';gray='#abb9c2'
fig,(ax,bx)=plt.subplots(1,2,figsize=(11.2,5.1))
fig.subplots_adjust(left=.084,right=.97,top=.74,bottom=.2,wspace=.32)
fig.text(.058,.9,'Hestia-2 grew redder as it brightened in the infrared',weight='bold',fontsize=19,color=ink)
fig.text(.058,.836,'The light that changed has a color closer to warm dust than to starlight.',fontsize=12,color=ink)
for a in [ax,bx]:
 a.spines[['right','top']].set_visible(False)
 a.spines[['left','bottom']].set_color(gray)
 a.tick_params(colors=ink,labelsize=9)
f1,f2=flux(M)
for ratio,co,style in [(slope(flux(M)),amber,'-'),(1.638,ink,'--')]:
 x=np.arange(11.4,19.5,.01);y=f1.mean()+ratio*(x-f2.mean())
 ax.plot(x,y,c=co,ls=style,zorder=-1)
ax.scatter(f2,f1,color=amber,edgecolor='white',s=50)
ax.set_xlim(11.3,19.65);ax.set_ylim(14,23.4)
ax.set_xlabel('4.6 μm flux (mJy)',color=ink);ax.set_ylabel('3.4 μm flux (mJy)',color=ink)
ax.text(11.6,22.74,'17 infrared visits',weight='bold',color=amber)
ax.text(11.6,22,'Dashed line = 4700 K star',color=ink)
ax.text(16.62,16.6,'Measured slope',color=amber)
ax.annotate('',xy=(17.7,19.8),xytext=(17.7,17.15),arrowprops=dict(arrowstyle='-',color=amber))
s=[r for r in read("sectors") if r["mode"]=='PDC']
for j in range(7):
 p=s[j*6:j*6+6];z=[float(r['range90_pct']) for r in p]
 bx.scatter(j,z[0],s=50,c=blue,marker='D',zorder=5);bx.scatter(j+np.linspace(-.15,.15,5),z[1:],s=20,c=gray)
bx.set_xticks(range(7),['4','31','42','43','44','70','71']);bx.set_xlim(-.5,6.6);bx.set_ylim(0,2.85)
bx.set_xlabel('TESS sector',color=ink);bx.set_ylabel('Optical variation (%)',color=ink)
bx.text(1.75,2.55,'Hestia-2',color=blue,weight='bold');bx.text(1.75,2.31,'Gray dots = five nearby stars',color='#566e80')
fig.text(.06,.042,'Left, 2010–2020 infrared measurements. Right, optical ranges between the 5th and 95th percentiles within each TESS sector.',size=9,color=ink)
fig.savefig('color.png',dpi=165)
