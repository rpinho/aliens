from probe import *
if __name__=='__main__':
 rows=json.load(open('maui.json'));rr={q['id']:q for q in json.load(open('../prior.json'))}if Path('../prior.json').exists()else {}
 with concurrent.futures.ThreadPoolExecutor(3)as pool:out=list(pool.map(fetch,[rr.get(q['id'],q)for q in rows]))
 p=Path('earlymanifest.json')
 if p.exists():assert json.load(open(p))==out
 else:p.write_text(json.dumps(out,indent=1))
