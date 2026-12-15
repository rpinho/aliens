from get import get,raw
raw.mkdir(exist_ok=True)
for k in ['A','G']:
 get('https://raw.githubusercontent.com/desihub/redrock-templates/0.8/rrtemplate-star-'+k+'.fits')
