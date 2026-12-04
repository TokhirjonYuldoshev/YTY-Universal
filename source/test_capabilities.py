"""Offline tests of the universal classification and text adapters."""
import importlib.util, pathlib, sys, tempfile, unittest
from unittest.mock import patch
P=pathlib.Path(__file__).resolve().parent/'prompts/capability_engine.py'
sys.path.insert(0,str(P.parent))
spec=importlib.util.spec_from_file_location('capability_engine',P); c=importlib.util.module_from_spec(spec);spec.loader.exec_module(c)
class UniversalTests(unittest.TestCase):
    def profile(self, **kw): return c.classify(kw)
    def test_unknown(self):
        r=self.profile(); self.assertEqual(r['modes'],['STANDARD','CHAT_ONLY']); self.assertEqual(r['permissions'],'NOT_EVALUATED');self.assertEqual(set(r['capabilities'].values()),{'UNKNOWN'})
    def test_evidence_required(self): self.assertEqual(self.profile(capabilities={'terminal':{'state':'AVAILABLE'}})['capabilities']['terminal'],'UNKNOWN')
    def test_agent(self): self.assertEqual(self.profile(context='FULL',capabilities={'terminal':{'state':'AVAILABLE','evidence':'session tool listed'}})['modes'],['FULL','AGENT'])
    def test_multi_agent(self): self.assertEqual(self.profile(capabilities={'delegate':{'state':'AVAILABLE','evidence':'test delivery acknowledged'}})['modes'],['STANDARD','MULTI_AGENT'])
    def test_read_only_tools(self): self.assertIn('CHAT_ONLY',self.profile(capabilities={'file_read':{'state':'AVAILABLE','evidence':'read test'}})['modes'])
    def test_offline_local_lite(self):
        r=self.profile(context='LITE',network='OFFLINE',locality='LOCAL',capabilities={'terminal':{'state':'AVAILABLE','evidence':'local run'},'internet_search':{'state':'AVAILABLE','evidence':'stale'}});self.assertEqual(r['modes'],['LITE','AGENT','LOCAL','OFFLINE']);self.assertEqual(r['network_policy'],'NO_NETWORK');self.assertEqual(r['capabilities']['internet_search'],'UNAVAILABLE')
    def test_exhausted_quota_pauses_agent_route_and_preserves_evidence(self):
        result = self.profile(context='FULL', locality='LOCAL', network='OFFLINE',
                              quota='EXHAUSTED', capabilities={
                                  'delegate': {'state':'AVAILABLE','evidence':'fixture'},
                                  'terminal': {'state':'AVAILABLE','evidence':'fixture'},
                              })
        self.assertEqual(result['modes'], ['FULL','CHAT_ONLY','LOCAL','OFFLINE','QUOTA_EXHAUSTED'])
        self.assertEqual(result['capabilities']['delegate'], 'AVAILABLE')
        self.assertEqual(result['permissions'], 'NOT_EVALUATED')
        for adapter in ('inline','api','file'):
            text = c.adapter_text(adapter,result,'Fixture')
            self.assertIn('Pause model calls and automatic delegation',text)
            self.assertIn('Preserve the current checkpoint',text)

    def test_unknown_quota_preserves_legacy_classification(self):
        self.assertEqual(self.profile(quota='UNKNOWN'),self.profile())
        with self.assertRaisesRegex(ValueError,'quota'):
            self.profile(quota='UNBOUNDED')

    def test_invalid_profiles(self):
        for p in ({'schema':True},{'context':[]},{'permissions':'ALL'},{'capabilities':{'new':{}}},{'capabilities':{'terminal':{'state':[]}}}):
            with self.subTest(p=p), self.assertRaises(ValueError): c.classify(p)
    def test_fallback(self): self.assertIn('terminal',self.profile()['fallback_required'])
    def test_file_adapter(self):
        s=c.adapter_text('file',self.profile(),r'D:\\YTY\\CHAT-PROMPT');self.assertIn('FILE_REFERENCE',s);self.assertIn('NO_ACCESS',s);self.assertIn('permissions separately',s)
    def test_missing_path(self):
        for p in (None,'','x\ny'):
            with self.subTest(p=p),self.assertRaises(ValueError): c.adapter_text('file',self.profile(),p)
    def test_inline_and_api(self):
        for kind in ('inline','api'):
            s=c.adapter_text(kind,self.profile());self.assertIn('PROMPT LITE v4.2.1',s);self.assertIn('ONE STANDARD',s);self.assertIn('approved project context',s)
        self.assertIn('no request sent',c.adapter_text('api',self.profile()))
    def test_portable_context_modes_include_distinct_instruction_depths(self):
        lite, standard, full = [
            c.adapter_text('inline',self.profile(context=mode))
            for mode in ('LITE','STANDARD','FULL')
        ]
        self.assertLess(len(lite),len(standard))
        self.assertLess(len(standard),len(full))
        for output in (lite,standard,full):
            self.assertIn('OUTCOME_UNKNOWN',output)
            self.assertIn('COMMON_RULES:END',output)
        self.assertIn('\n## Режимы\n',standard)
        self.assertNotIn('\n## Режимы\n',lite)
        self.assertIn('\n---\nYTY_MASTER_AI_PROJECT_PROTOCOL.md\n',full)
        self.assertIn('\n---\nPROMPT_ROUTER.md\n',full)

    def test_adapter_no_file_mutation(self):
        with tempfile.TemporaryDirectory() as d:
            p=pathlib.Path(d);(p/'PROMPT_LITE.md').write_text('test');before=list(p.iterdir());c.adapter_text('inline',self.profile(),catalog=p);self.assertEqual(before,list(p.iterdir()));self.assertEqual((p/'PROMPT_LITE.md').read_text(),'test')


class LocalProbeTests(unittest.TestCase):
    def test_probe_does_not_infer_permission_or_quota(self):
        with patch.object(c.shutil, 'which',
                          side_effect=lambda name: '/fixture/git' if name == 'git' else None):
            result = c.probe_local()
        self.assertTrue(result['cli_on_path']['git'])
        self.assertFalse(result['cli_on_path']['codex'])
        self.assertEqual(result['permissions'], 'NOT_EVALUATED')
        self.assertEqual(result['network'], 'UNKNOWN')
        self.assertEqual(result['quota'], 'UNKNOWN')


if __name__=='__main__':unittest.main()
