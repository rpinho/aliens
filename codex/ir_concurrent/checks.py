import unittest
from pair import *
class Test(unittest.TestCase):
    def test_extra(self):
        for t in [450,800,1600]:
            self.assertAlmostEqual(extra(4.70,t,2),3.)
            self.assertAlmostEqual(extra(4.70,t,.5),1.5)
            np.testing.assert_allclose(extra(np.array([.9,1.3,1.9]),t,0.),np.ones(3))
    def test_known_fit(self):
        for m in MODE:
            records=[]
            for i,(b,r) in enumerate([(.92,2.95),(1.34,4.10),(1.90,4.70)]):
                short=np.linspace(b*.94,b*1.06,15)
                long=np.linspace(r*.95,r*1.05,15)
                q=predictions(m,short,long)[387]
                records.append(np.column_stack([short,long,np.exp(q),np.exp(q)]))
            np.testing.assert_allclose(evaluate(records,m),0,atol=1e-12)
            self.assertGreaterEqual(evaluate(records,m,details=True)[3],1)
    def test_column(self):
        for m in MODE:
            b=np.array([.92,1.34,1.90]);r=np.array([2.95,4.1,4.7])
            q=predictions(m,b,r)
            self.assertEqual(q.shape,(74340 if m=='epsf' else 18270,3))
            self.assertTrue(np.all(q[1]>q[0]))
            np.testing.assert_allclose(q[42],q[0])
            np.testing.assert_allclose(predictions(m,r,b),-q)
    def test_flags(self):
        z=np.zeros((5,9,9));z[:,4,4]=30
        f=np.full(z.shape,(1<<21)|(1<<12),dtype='i8')
        f[1,4,4]|=1;f[2,ring]|=1;f[3,:,:]|=1;f[4,2,2]|=1
        np.testing.assert_array_equal(quality(z,f,np.ones_like(z))[0],[True,False,False,False,False])
    def test_blind(self):
        self.assertNotIn(ID,REF)
        self.assertRaises(RuntimeError,measure,True,False)
        self.assertRaises(RuntimeError,holdout,[])
        for path in ['field.csv','long_field.csv','residuals.csv']:
            if Path(path).exists():self.assertFalse(any(q['source']==ID for q in read(path)))
        if Path('decision.json').exists():
            passed=json.loads(Path('decision.json').read_text())
            self.assertNotIn('epsf',passed)
            if Path('target.csv').exists():
                self.assertTrue(passed)
                for q in read('target.csv'):
                    self.assertIn(q['method'],passed)
                    self.assertGreaterEqual(float(q['limited_factor'])+1e-8,float(q['factor']))
                    self.assertEqual(float(q['factor'])>1.25,int(q['n_compatible'])==0)
            if not passed:self.assertFalse(Path('object.npz').exists())
    def test_joins(self):
        if not Path('files.json').exists():self.skipTest('before all cutouts')
        catalogs=[json.loads(Path(p).read_text())for p in ['files.json','longer.json','d6.json']]
        key=lambda x:(x['release'],x['obs_id'])
        for q in catalogs[0]:
            matches=[r for r in catalogs[1]if key(q)==key(r) and r['d']==q['d']+3]
            self.assertEqual(len(matches),1)
            self.assertLessEqual(abs(q['mjd']-matches[0]['mjd'])*86400,1.)
        for tag in ['field','object']:
            if Path(tag+'_pairs.csv').exists():
                for q in read(tag+'_pairs.csv'):
                    self.assertLessEqual(float(q['max_delta_s']),1.)
                    self.assertGreaterEqual(int(q['pairs']),8)
                    self.assertGreaterEqual(min(float(q['snr_blue']),float(q['snr_red'])),12.)
if __name__=='__main__':unittest.main()
