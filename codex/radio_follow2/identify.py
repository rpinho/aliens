from test import *
def match():
 candidates={i:np.load(f'../raw/p{i}_4.npz')['power']for i in [2,19,31,42,48]}
 estimates=register(candidates)
 print(estimates[:8])
 print([max(t for t in estimates if t[1]==i)for i in candidates])
if __name__=='__main__':match()
