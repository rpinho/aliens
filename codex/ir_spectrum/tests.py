"""Run from here and outer/ with the corresponding modules."""
import os,sys
sys.path.insert(0,os.getcwd())
from gates import *
import unittest
class Test(unittest.TestCase):
    def test_blind(self):
        self.assertRaises(RuntimeError,cut,Path('.'),True,False)
        self.assertRaises(RuntimeError,measure,True,[])
        self.assertNotIn(ID,REF)
        self.assertFalse(set([ID]).intersection(np.load('field.npz')['keys']))
        self.assertTrue(all(r['source']!=ID for r in read('field.csv')))
        if not Path('../field.npz').exists():
            self.assertEqual(json.loads(Path('decision.json').read_text()),[])
            self.assertFalse(Path('object.npz').exists())
    def test_numerical(self):
        z=np.load('field.npz')
        p=z['psf'].astype(float);a=np.array([.12,-.39,.45]);b=np.array([-.22,.13,.5])
        k=np.arange(3);w=np.ones(3)*.8
        f,dx,dy=template(p,k,a,b)
        np.testing.assert_allclose(dx,(template(p,k,a+1e-6,b)[0]-f)/1e-6,atol=1e-8)
        np.testing.assert_allclose(dy,(template(p,k,a,b+1e-6)[0]-f)/1e-6,atol=1e-8)
        for mode in ['epsf','gaussian']:
            h=f if mode=='epsf' else np.exp(-.5*((x-a[:,None])**2+(y-b[:,None])**2)/.8**2)/(2*np.pi*.8**2)
            r=fit(h*17+.2,np.ones_like(h,bool),p,k,w,mode)
            np.testing.assert_allclose(r,np.stack((a,b,np.full(3,17)),axis=1),atol=1e-5)
    def test_instrument(self):
        z=np.zeros((5,9,9));z[:,4,4]=30
        f=np.full(z.shape,(1<<21)|(1<<12),dtype='i8');f[1,4,4]|=1
        f[2,ring]|=1;f[3,:,:]|=1
        z[4,4,4]=np.nan
        np.testing.assert_array_equal(quality(z,f,np.ones_like(z))[0],[True,False,False,False,False])
        self.assertEqual(len(json.loads(Path('files.json').read_text())),56)
        self.assertAlmostEqual(S,.104309,5)
        self.assertEqual(season(60900),1);self.assertEqual(season(61100),2);self.assertEqual(season(61280),3)
    def test_experiments(self):
        d=json.loads(Path('decision.json').read_text())
        for m in ['epsf','gaussian']:
            a=[r for r in read('control_summary.csv') if r['mode']==m]
            false=np.mean([float(r['fractional_shift'])<-.25 for r in a])
            b=[r for r in read('gate.csv') if r['mode']==m]
            self.assertAlmostEqual(false,float(b[0]['false_rate']))
            if m in d:
                self.assertGreaterEqual(len(a),12)
                self.assertLessEqual(false,.05)
                self.assertLess(float(b[0]['p90_along']),.40)
            for r in read('injections.csv'):
                self.assertEqual(int(r['n']),3000)
        if 'color' in d:self.assertIn('epsf',d)
        if Path('object.npz').exists():
            self.assertTrue(d)
            self.assertEqual(list(np.load('object.npz')['keys']),[ID])
            for r in read('holdout_summary.csv'):
                self.assertIn(r['mode'],d)
                self.assertEqual(r['source'],ID)
                self.assertGreaterEqual(float(r['peak_snr']),12)
                self.assertGreaterEqual(int(r['n']),16)
                if r['mode']=='epsf':self.assertIn('color',d)
if __name__=='__main__':unittest.main()
