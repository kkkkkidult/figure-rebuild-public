import unittest
from reactions import compile_plan, runs


def sample():
    return dict(pixels=[100,100],slide_pt=[300,200],items=[dict(id='a',edges_px=[5,5,23,15],
        parts=[['H','base'],['2','sub'],['O','base']],reviewed=True)],paths=[
        dict(id='left',points_px=[[70,50],[25,50]],reviewed=True),
        dict(id='up',points_px=[[50,70],[50,20]],outline_px=4,reviewed=True)])


class Reactions(unittest.TestCase):
    def test_direction_and_crossing(self):
        a,b=compile_plan(sample())['paths']
        self.assertEqual(a['points_pt'],[[190,100],[100,100]])
        self.assertEqual(b['tip_pt'],[150,40]); self.assertFalse(b['arrowhead'])
        self.assertEqual(b['points_pt'][0],b['points_pt'][-1])
        self.assertEqual(b['points_pt'][3],b['tip_pt'])

    def test_curve(self):
        d=sample();d['paths'][0]['points_px'].insert(1,[57,65])
        self.assertEqual(compile_plan(d)['paths'][0]['points_pt'][1],[164,130])

    def test_review(self):
        d=sample();d['items'][0]['reviewed']='yes';del d['paths'][1]['reviewed']
        out=compile_plan(d);self.assertFalse(out['labels']);self.assertEqual(out['pending'],['a','up'])

    def test_offsets(self):
        r=runs([['𝑋','base'],['2','sub'],['·−','sup']]);self.assertEqual(r['ranges'],[[0,2,'base'],[2,3,'sub'],[3,5,'sup']]);self.assertEqual(r['text'],'𝑋2·−')
        self.assertEqual(compile_plan(sample())['labels'][0]['ranges'][1],[1,2,'sub'])

    def test_invalid_path(self):
        for pts in ([[0,0],[1,1]],[[0,10],[0,80]],[[8,8],[8,8]],[[10,10],[-2,9]]):
            d=sample();d['paths'][1]['points_px']=pts
            with self.assertRaises(ValueError): compile_plan(d)

    def test_invalid_mark(self):
        for parts in ([],[['','base']],[['A','up']]):
            with self.assertRaises(ValueError): runs(parts)

    def test_duplicate(self):
        d=sample();d['paths'][1]['id']='a'
        with self.assertRaises(ValueError): compile_plan(d)


if __name__=='__main__': unittest.main()
