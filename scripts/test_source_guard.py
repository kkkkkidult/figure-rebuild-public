import json
import subprocess
import sys
import tempfile
import unittest
from copy import deepcopy
from pathlib import Path
from PIL import Image
from coordinates import place
from reactions import compile_plan
from source_guard import checked, identify


class Replacement(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        root = Path(temp.name)
        self.img, self.ref, self.work = [root / s for s in ('figure.png','reference.json','work.json')]
        self.setup_source(120, 80)

    def setup_source(self, w, h):
        Image.new('RGB', (w,h), 'white').save(self.img)
        src = identify(self.img)
        meta = dict(reviewed=True, reviewed_on=src['source_sha256'])
        self.d = dict(**src, slide_pt=[330,210], inset_pt=5, items=[
            dict(id='a', edges_px=[2,5,18,15], parts=[['X','base'],['2','sub'],['•−','sup']], **meta),
            dict(id='b', edges_px=[w-19,5,w-2,15], parts=[['Y','base']], **meta)], paths=[
            dict(id='arrow', points_px=[[18,10],[w-19,10]], from_id='a', to_id='b', arrowhead=True, dash=False, **meta),
            dict(id='guide', points_px=[[18,15],[30,28],[w-19,15]], from_id='a', to_id='b', arrowhead=False, dash=True, **meta)])
        self.ref.write_text(json.dumps(self.d), encoding='utf-8')

    def check(self):
        self.work.write_text(json.dumps(self.d), encoding='utf-8')
        return checked(self.img, self.ref, self.work, compile_plan, 'reaction')

    def test_same_name_same_size_new_pixel(self):
        im = Image.new('RGB', (120,80), 'white'); im.putpixel((1,1), (0,0,0)); im.save(self.img)
        with self.assertRaisesRegex(ValueError, 'source changed'): self.check()

    def test_replace_and_return(self):
        old = self.img.read_bytes(); first = self.check()
        Image.new('RGB', (80,120)).save(self.img)
        with self.assertRaises(ValueError): self.check()
        self.img.write_bytes(old)
        self.assertEqual(first, self.check())

    def test_relabeling_only_hash_is_not_review(self):
        Image.new('RGB',(120,80),'red').save(self.img)
        self.d.update(identify(self.img)); self.ref.write_text(json.dumps(self.d))
        with self.assertRaisesRegex(ValueError, 'review required'): self.check()

    def test_wrong_size(self):
        self.d['pixels'] = [80,120]
        with self.assertRaisesRegex(ValueError, 'dimensions'): self.check()

    def test_remeasure(self):
        for w,h in [(80,160),(320,80),(80,80),(173,103)]:
            with self.subTest(size=(w,h)):
                self.setup_source(w,h); out=self.check(); x,y=out['origin_pt']; k=out['scale']
                self.assertAlmostEqual(x*2+k*w,330); self.assertAlmostEqual(y*2+k*h,210)
                self.assertAlmostEqual(min(x,y),5)
                self.assertEqual(out['paths'][0]['tip_pt'],[round(x+(w-19)*k,5),round(y+10*k,5)])

    def test_no_tip_on_guide(self):
        g=self.check()['paths'][1]
        self.assertTrue(g['dash']); self.assertFalse(g['arrowhead']); self.assertIsNone(g['tip_pt'])

    def test_inventory(self):
        original=deepcopy(self.d)
        for field in ('items','paths'):
            for case in ('drop','add','duplicate','unreviewed'):
                with self.subTest(field=field,case=case):
                    self.d=deepcopy(original); records=self.d[field]
                    if case=='drop': records.pop()
                    elif case=='add': records.append(dict(records[0],id='extra'))
                    elif case=='duplicate': records.append(records[0])
                    else: records[0]['reviewed']=False
                    with self.assertRaises(ValueError): self.check()

    def test_direction_and_topology(self):
        for k,v in [('points_px',[[101,10],[18,10]]),('points_px',[[18,10],[35,30],[101,10]]),
                    ('to_id','other'),('dash',True),('arrowhead',False),('arrowhead','false')]:
            with self.subTest(key=k,value=v):
                old=self.d['paths'][0][k]; self.d['paths'][0][k]=v
                with self.assertRaises(ValueError): self.check()
                self.d['paths'][0][k]=old

    def test_label_changes(self):
        for i,v in [(0,['Z','base']),(1,['2','base']),(2,['•+','sup']),(2,['−','sup'])]:
            with self.subTest(value=v):
                parts=self.d['items'][0]['parts']; old=parts[i]; parts[i]=v
                with self.assertRaises(ValueError): self.check()
                parts[i]=old

    def test_old_layout(self):
        self.d['items'][1]['edges_px']=[18,6,29,20]
        with self.assertRaisesRegex(ValueError,'edges_px'): self.check()

    def test_no_self_comparison(self):
        with self.assertRaises(ValueError): checked(self.img,self.ref,self.ref,compile_plan,'reaction')

    def test_missing_line_style(self):
        del self.d['paths'][1]['arrowhead']
        with self.assertRaisesRegex(ValueError,'explicit'): self.check()

    def test_regions_guard(self):
        self.d.pop('paths'); self.ref.write_text(json.dumps(self.d)); self.work.write_text(json.dumps(self.d))
        self.assertEqual(len(checked(self.img,self.ref,self.work,place,'regions')['items']),2)
        Image.new('RGB',(120,80),'blue').save(self.img)
        with self.assertRaises(ValueError): checked(self.img,self.ref,self.work,place,'regions')

    def test_cli_blocks_unbound(self):
        for name in ('coordinates','reactions'):
            result=subprocess.run([sys.executable,'-B',str(Path(__file__).with_name(name+'.py')),str(self.ref)],capture_output=True)
            self.assertNotEqual(result.returncode,0); self.assertFalse(result.stdout)

    def test_cli_produces_only_checked_plan(self):
        self.check(); cmd=[sys.executable,'-B',str(Path(__file__).with_name('reactions.py')),str(self.work),'--image',str(self.img),'--reference',str(self.ref)]
        self.assertEqual(json.loads(subprocess.check_output(cmd))['source_sha256'],identify(self.img)['source_sha256'])
        Image.new('RGB',(120,80),'green').save(self.img); result=subprocess.run(cmd,capture_output=True)
        self.assertNotEqual(result.returncode,0); self.assertFalse(result.stdout)


if __name__ == '__main__': unittest.main()
