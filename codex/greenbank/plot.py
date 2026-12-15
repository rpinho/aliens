"""Numerical chart of empirical line positions and control ranks."""
from diagnostics import *
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
fig,(a,b)=plt.subplots(1,2,figsize=(11.2,4.7),gridspec_kw={'width_ratios':[1.4,1]})
fig.subplots_adjust(left=.09,right=.96,top=.75,bottom=.25,wspace=.39)
ink='#173249';red='#b64422';teal='#117574'
fig.text(.06,.916,'Two distant pointings, one frequency label',weight='bold',size=17,color=ink)
fig.text(.06,.842,'Green Bank Telescope   /   Breakthrough Listen   /   May 2016',size=10,color=ink)
for ax in (a,b):
 ax.spines[['right','top']].set_visible(False)
 ax.spines[['bottom','left']].set_color('#9fadb9');ax.tick_params(colors=ink,labelsize=9)
 ax.grid(axis='y',color='#e5eaef');ax.set_axisbelow(True)
rows=list(csv.DictReader(open('rows.csv')))
for i in range(0,12,2):
 for r in rows:
  if int(r['scan'])!=i:continue
  x=(pmid[i]-pmid[i//6*6]+float(r['t'])+144)/60.
  a.scatter(x,float(r['near_peak']),s=20,edgecolor=red if i<6 else teal,facecolor=(red if i<6 else teal) if int(r['peak_match']) else 'white',zorder=4)
a.text(0,608,'HIP 100064  ·  May 21',color=red,fontsize=10)
a.text(0,300,'HIP 54677  ·  May 9',color=teal,fontsize=10)
a.axhline(0,c='#677688',ls='--',lw=1)
a.set(ylabel='Offset from 1412.48393 MHz (Hz)',xlabel='Minutes from first scan on each date',ylim=(-30,675),xlim=(-1,34))
q=[r for r in csv.DictReader(open('validation.csv')) if r['width']=='3' and r['scan']=='joint']
for i,r in enumerate(q):
 z=float(r['score']);b.bar(i,z,width=.6,color=[teal,red,'#96afbd'][i])
 b.text(i,z+.13,f'{z:.2f}',ha='center',color=ink,weight='bold')
b.set(xticks=[0,1,2],xticklabels=['Initial\n18 rows','Held back\n30 rows','Combined\n48 rows'],ylim=(0,4.7),ylabel='Off-target score  ·  HIP 54677 sequence')
fig.text(.08,.066,'Hollow marks show two peaks selected near the earlier fitted track.',fontsize=8.5,color=ink)
fig.text(.605,.066,'The withheld rows missed the replication criterion.',fontsize=8.5,color=red)
fig.savefig('tracks.png',dpi=150,facecolor='white')
