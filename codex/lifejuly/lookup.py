from get import *
if __name__=='__main__':
 for a,b in [('2022-07-04','2022-07-05'),(2459764.81,2459765.74)]:
  query(a,b)
 (folder/'checkmanifest.json').write_text(json.dumps(log,indent=1))
