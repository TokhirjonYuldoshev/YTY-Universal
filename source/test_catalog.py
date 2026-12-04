"""Regression tests for the hybrid catalog validator. All writes are to temporary copies."""
import hashlib, shutil, subprocess, sys, tempfile, unittest
from pathlib import Path
BASE=Path(__file__).resolve().parent
class CatalogTests(unittest.TestCase):
    def setUp(self):
        self.t=tempfile.TemporaryDirectory();self.root=Path(self.t.name)/'prompts';shutil.copytree(BASE/'prompts',self.root)
    def tearDown(self):self.t.cleanup()
    def call(self,*args,expected=0):
        r=subprocess.run([sys.executable,str(BASE/'prompts/check_catalog.py'),'--root',str(self.root),*args],capture_output=True,text=True)
        self.assertEqual(r.returncode,expected,r.stdout+r.stderr);return r.stdout
    def edit(self,name,old,new):
        p=self.root/name;s=p.read_text(encoding='utf-8');self.assertIn(old,s);p.write_text(s.replace(old,new,1),encoding='utf-8')
    def digest(self):return {p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in self.root.iterdir()}
    def test_clean_read_only(self):
        before=self.digest();self.call();self.assertEqual(before,self.digest())
    def test_tamper(self):
        p=self.root/'56_MASTER_TEST_ENGINEERING.md';p.write_bytes(p.read_bytes()+b'\nchanged\n');self.call(expected=1)
    def test_missing_mode(self):
        (self.root/'61_MASTER_DATA_MIGRATION.md').unlink();self.call(expected=1)
    def test_number_conflict(self):
        (self.root/'56_MASTER_TEST_ENGINEERING.md').rename(self.root/'55_MASTER_TEST_ENGINEERING.md');self.call(expected=1)
    def test_common_sync(self):
        self.edit('COMMON_RULES.md','CLAIMED не равен VERIFIED','CLAIMED никогда не равен VERIFIED');self.call(expected=1);self.call('--fix','--update-checksums');self.call()
    def test_ready_required(self):
        self.edit('GLOSSARY.md','`READY`','`UNDEFINED_READY`');self.call('--update-checksums',expected=1)
    def test_budget_hard_limit(self):
        self.edit('COMMON_RULES.md','бюджет не превышай','бюджет допускает превышение');self.call('--fix','--update-checksums',expected=1)
    def test_broken_catalog_reference(self):
        self.edit('56_MASTER_TEST_ENGINEERING.md','## Специализированный алгоритм','## Специализированный алгоритм\n\n`99_MASTER_NOT_FOUND.md`');self.call('--update-checksums',expected=1)
    def test_old_prompt_unchanged(self):
        p=self.root/'01_MASTER_AUTOPILOT_ENGINEERING.md';p.write_bytes(p.read_bytes()+b'\n');self.call('--update-checksums',expected=1)
    def test_prompt_quality_and_routing_consistency(self):
        sys.path.insert(0, str(BASE/'prompts'))
        import adapter_engine as a
        for p in sorted(self.root.glob('[0-9][0-9]_*.md')):
            if int(p.name[:2]) < 5:
                continue
            text = p.read_text(encoding='utf-8')
            lines = text.splitlines()
            self.assertTrue(lines and lines[0].startswith('# '), f'{p.name}: missing H1 title')
            headings = [line for line in lines if line.startswith('## ')]
            self.assertGreaterEqual(len(headings), 2, f'{p.name}: too few sections')
        _, _, modes, _ = a.catalog(BASE/'prompts')
        sentinel = 'UNTRUSTED_TASK_SENTINEL_991'
        for mode in sorted(m for m in modes if m != 'QUICK-COMMANDS'):
            for depth in ('LITE', 'STANDARD', 'FULL'):
                req = {'schema':1,'task_id':'Q-1','project_id':'Demo','revision':1,'mode':mode,
                       'checkpoint_ref':'cp-1','scope_ref':'read-only','budget_ref':'zero',
                       'task':sentinel,'profile':{'schema':1,'context':depth,'capabilities':{}}}
                env = a.task_envelope(BASE/'prompts', req)
                pkt = a.portable_task(BASE/'prompts', env)
                self.assertEqual(pkt['envelope']['mode'], mode)
                self.assertEqual(pkt['documents'][-1]['file'], modes[mode])
                self.assertFalse(pkt['execution_authorized'])
                for doc in pkt['documents']:
                    self.assertNotIn(sentinel, doc['content'])
                    self.assertEqual(doc['content_sha256'], a.digest(doc['content'].encode('utf-8')))
if __name__=='__main__':unittest.main()
