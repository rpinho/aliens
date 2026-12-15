import unittest
from gate import *
class Regression(unittest.TestCase):
    def test_protected(self):
        self.assertRaises(RuntimeError,measure_positions,True,[])
        self.assertNotIn(ID,np.load('field.npz')['keys'])
        self.assertNotIn(ID,REF)
        for r in load('control_peers.csv'):
            self.assertNotIn(ID,[r['source'],r['peer']])
            self.assertNotEqual(r['source'],r['peer'])
        for r in load('field_positions.csv'):self.assertNotEqual(r['source'],ID)
        if Path('object.npz').exists():
            self.assertEqual(list(np.load('object.npz')['keys']),[ID])
            self.assertNotIn((5,'gaussian'),[(int(q['detector']),q['method'])for q in load('object_positions.csv')])
    def test_projected_geometry(self):
        self.assertAlmostEqual(float(U@V),0.)
        self.assertAlmostEqual(np.linalg.norm(U),1.)
        np.testing.assert_array_equal(tests(np.array([-.39*U,-.41*U,-.51*U,.6*V])),[[0,0],[1,0],[1,1],[0,1]])
        for d in [5,6]:
            row=next(x for x in load('images.csv')if x['method']=='epsf'and int(x['detector'])==d and x['case']=='fixed')
            self.assertLess(abs(float(row['median_along'])+1.65*F[d]),.025)
    def test_difference(self):
        group=defaultdict(dict)
        for i in range(12):
            s=1+i//4;date=[60900,61066,61250][s-1]
            shift=np.array([2.5*s,-.12*s])
            for d in [3,5,6]:
                group[d][i]=np.array([*(shift-1.65*F[d]*U),date,s])
        for d in [5,6]:
            np.testing.assert_allclose(pairs(group,d)[0][:2],-1.65*F[d]*U)
        for i in range(5):group[6][i][2]+=2/86400
        self.assertIsNone(pairs(group,6))
    def test_decisions(self):
        passed=json.loads(Path('decision.json').read_text())
        self.assertEqual(passed,[[5,'epsf'],[6,'epsf'],[6,'gaussian']])
        for tag in ['control','holdout']:
            path=Path(tag+'_stats.csv')
            if not path.exists():continue
            rows=load(path)
            for r in rows:
                if tag=='holdout':self.assertIn([int(r['detector']),r['method']],passed)
                v=np.array([float(r[k])for k in ['east','north']])
                self.assertAlmostEqual(float(r['radius']),np.linalg.norm(v),places=7)
                self.assertAlmostEqual(float(r['along']),float(v@U),places=7)
                self.assertAlmostEqual(float(r['east']),float(r['field_e'])-float(r['peer_e']),places=7)
                self.assertLess(float(r['expected_along']),-.90)
    def test_flags(self):
        z=np.zeros((5,9,9));z[:,4,4]=30
        f=np.full(z.shape,(1<<21)|(1<<12),dtype='i8')
        f[1,4,4]|=1;f[2,ring]|=1;f[3,:,:]|=1;f[4,2,2]|=1
        np.testing.assert_array_equal(quality(z,f,np.ones_like(z))[0],[True,False,False,False,False])
if __name__=='__main__':unittest.main()
