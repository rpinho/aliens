from power import *
def extra():
 x=next(x for x in csv.DictReader(open('literature.csv'))if x['cand_id']=='F22-04')
 for j in range(530888,530904,3):
  r=read(Path(f'records/{j}.json'));assert (r['target']==x['target'])==((j-530888)%6==0)
  yield x,r
if __name__=='__main__':
 test()
 with ThreadPoolExecutor(4)as pool:list(pool.map(task,list(extra())))
