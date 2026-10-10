"""CPU regression and explicit fixture generator. Blender test is separate."""
import copy
import json
import sys
import tempfile
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from input_views import compile_views, sha, drawing_svg

def fixture(base):
    brief=base/'design-brief.txt'
    brief.write_text('Synthetic linkage test: straight leg, seat height 400 mm, arm height 600 mm. Not a chair reconstruction.')
    coords={'leg0':[300,-300,0], 'leg1':[250,-230,400],
            'a0':[280,-200,600], 'a1':[320,-200,600],
            'a2':[280,200,600], 'a3':[320,200,600]}
    points={k:{'basis':'design_assumed','source_ids':['brief'],
               'views':{'front':[x,z],'side':[y,z],'top':[x,y]}}
            for k,(x,y,z) in coords.items()}
    return {'schema':'furniture-input-views-1','units':'mm','coordinate_tolerance_mm':0.1,
            'sources':[{'id':'brief','path':str(brief.resolve()),'sha256':sha(brief),'kind':'design_assumed'}],
            'points':points,
            'parts':[{'id':'TestLeg','type':'straight_rod','endpoints':['leg0','leg1'],'radius_mm':12},
                     {'id':'TestArm','type':'section_grid','rows':[['a0','a1'],['a2','a3']],'thickness_mm':10}],
            'relations':[{'id':'arm-above-seat','type':'height_delta','points':['a0','leg1'],'range_mm':[190,270]}]}

class InputTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory(); self.base=Path(self.temp.name);self.data=fixture(self.base)
    def tearDown(self): self.temp.cleanup()
    def test_known_coordinates(self):
        c=compile_views(self.data,self.base); self.assertEqual(c['points']['leg1'],[250,-230,400])
    def test_height_mutation_changes_geometry_input(self):
        old=compile_views(self.data,self.base)
        for k in ('a0','a1','a2','a3'):
            for v in ('front','side'): self.data['points'][k]['views'][v][1]+=50
        new=compile_views(self.data,self.base)
        self.assertEqual(new['points']['a0'][2]-old['points']['a0'][2],50)
        self.assertEqual(old['points']['leg1'],new['points']['leg1'])
    def test_conflicting_views_rejected(self):
        self.data['points']['a0']['views']['side'][1]=400
        with self.assertRaisesRegex(ValueError,'View conflict'):compile_views(self.data,self.base)
    def test_low_arm_rejected_before_model(self):
        for k in ('a0','a1','a2','a3'):
            for v in ('front','side'):self.data['points'][k]['views'][v][1]=410
        with self.assertRaisesRegex(ValueError,'Drawing relation'):compile_views(self.data,self.base)
    def test_changed_source_rejected(self):
        (self.base/'design-brief.txt').write_text('changed')
        with self.assertRaisesRegex(ValueError,'Source hash'):compile_views(self.data,self.base)
    def test_missing_view_rejected(self):
        del self.data['points']['leg1']['views']['top']
        with self.assertRaises(ValueError):compile_views(self.data,self.base)
    def test_unknown_constructor_rejected(self):
        self.data['parts'][0]['type']='unconstrained_spline'
        with self.assertRaises(ValueError):compile_views(self.data,self.base)
    def test_nan_rejected(self):
        self.data['points']['leg1']['views']['top'][0]=float('nan')
        with self.assertRaises(ValueError):compile_views(self.data,self.base)
    def test_unused_point_rejected(self):
        self.data['points']['orphan']=copy.deepcopy(self.data['points']['a0'])
        with self.assertRaisesRegex(ValueError,'Unused'):compile_views(self.data,self.base)
    def test_svg_has_all_input_views(self):
        s=drawing_svg(self.data)
        for name in ('FRONT','SIDE','TOP','leg0','a3'): self.assertIn(name,s)

if __name__=='__main__':
    if len(sys.argv)>1 and sys.argv[1]=='--fixture':
        base=Path(sys.argv[2]).resolve();base.mkdir(parents=True,exist_ok=True)
        data=fixture(base);(base/'input.json').write_text(json.dumps(data,indent=2))
    else: unittest.main()
