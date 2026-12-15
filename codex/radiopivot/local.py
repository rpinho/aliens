from stress import *
def main():
 t,z,h=load();z=local(z,1024)
 k=np.rint(predict(train(),t[:,None]+x)['local_circle']/df).astype(int)+16384
 insert(z,k)
 alternative(z,t,h)
 p=Path('../painter99572')
 if not p.exists():p=Path('../../../outputs/alien-life/painter99572')
 y=np.load(p/'window.npz')['y'][:,:,8192:-8192].astype(float)
 assert y.shape==(6,16,32768)
 m=y.reshape(6,16,-1,1024);m-=np.median(m,-1,keepdims=True);m/=1.4826022185*np.median(abs(m),-1,keepdims=True)
 t=np.rint([(v['header']['tstart']-57514)*86400-40640 for v in json.loads((p/'headers.json').read_text())])
 k=np.rint(predict(train(),t[:,None]+x)['local_circle']/df).astype(int)+16384
 a=cells(y,k).sum(1)
 print('original six tile1024 scheduled scores',scaled(a).round(4))
 print('original at or above counts',np.sum(a[:,1:]>=a[:,:1],axis=1))
if __name__=='__main__':main()
