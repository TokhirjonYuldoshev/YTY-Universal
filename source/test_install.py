import contextlib, io, json, os, shutil, tempfile, unittest
from pathlib import Path
from unittest.mock import patch
import install as x

BASE=Path(__file__).resolve().parent
class InstallerTests(unittest.TestCase):
    def setUp(self):
        self.t=tempfile.TemporaryDirectory(); self.root=Path(self.t.name)/'root'; self.root.mkdir()
        self.repo=self.root/'GitHub'/'Project A'; self.repo.mkdir(parents=True); (self.repo/'.git').mkdir()
        self.other=self.root/'GitHub'/'Project B'; self.other.mkdir(); (self.other/'.git').write_text('gitdir: elsewhere')
        self.agents=self.repo/'AGENTS.md'; self.agents.write_bytes(b'\xef\xbb\xbf# Existing rules\r\nNever publish.\r\n')
        self.original=self.agents.read_bytes()
        self.secret=self.root/'Secrets'; self.secret.mkdir(); (self.secret/'do-not-touch.txt').write_text('sentinel')
    def tearDown(self): self.t.cleanup()
    def plan(self, names=(), all=False): return x.build_plan(self.root,BASE,names,all)
    def test_unicode_cli_json_with_legacy_console_encoding(self):
        import subprocess
        import sys

        project_name = 'Project \u041f\u0440\u0438\u0435\u043c\u043a\u0430'
        self.repo.rename(self.repo.with_name(project_name))
        result = subprocess.run(
            [sys.executable, '-B', str(BASE/'install.py'), '--root', str(self.root),
             '--project', project_name],
            env={**os.environ, 'PYTHONIOENCODING': 'cp1251'}, check=True,
            capture_output=True,
        )
        self.assertEqual(json.loads(result.stdout)['selected'], [project_name])

    @unittest.skipUnless(os.name == 'nt', 'Windows filename alias behavior')
    def test_existing_agents_case_alias_is_preserved(self):
        lowercase = self.repo / 'agents.md'
        self.agents.rename(lowercase)
        if not self.agents.exists():
            self.skipTest('Fixture filesystem is case-sensitive')
        x.apply(self.plan(names=['Project A']))
        self.assertIn('agents.md', {entry.name for entry in self.repo.iterdir()})
        self.assertTrue(lowercase.read_bytes().startswith(self.original))
        self.assertEqual(self.plan(names=['Project A'])['changes'], [])

    def test_bundle_integrity(self): self.assertEqual(len(x.load_bundle(BASE)[1]),93)
    def test_discovery_and_read_only(self):
        p=self.plan(); self.assertEqual([a.name for a in p['candidates']],['Project A','Project B']); self.assertFalse((self.root/'AI-STANDARD').exists()); self.assertEqual(self.agents.read_bytes(),self.original)
    def test_shared_only(self):
        p=self.plan(); x.apply(p); self.assertEqual(self.agents.read_bytes(),self.original); self.assertFalse((self.other/'AGENTS.md').exists()); self.assertEqual(len(self.plan()['changes']),0)
    def test_selected_install_and_idempotence(self):
        p=self.plan(['Project A']); backup=x.apply(p); a=self.agents.read_bytes(); self.assertTrue(a.startswith(self.original)); self.assertEqual(a.count(x.BEGIN.encode()),1); self.assertTrue(b'\r\n' in a); self.assertFalse((self.other/'AGENTS.md').exists()); self.assertEqual(len(self.plan(['Project A'])['changes']),0); self.assertEqual((self.secret/'do-not-touch.txt').read_text(),'sentinel'); self.assertEqual(json.loads((backup/'journal.json').read_text())['status'],'VERIFIED')
    def test_explicit_all(self):
        x.apply(self.plan(all=True)); self.assertTrue((self.other/'AGENTS.md').exists()); self.assertEqual(len(self.plan(all=True)['changes']),0)
    def test_unknown_selection(self):
        with self.assertRaises(x.InstallError): self.plan(['../Secrets'])
    def test_override(self):
        (self.repo/'AGENTS.override.md').write_text('keep')
        with self.assertRaises(x.InstallError): self.plan(['Project A'])
        self.assertFalse((self.root/'AI-STANDARD').exists())
    def test_drift(self):
        p=self.plan(); x.apply(p); f=p['store']/'SKILL.md'; f.write_text('local change')
        with self.assertRaises(x.InstallError): self.plan()
        self.assertEqual(f.read_text(),'local change')
    def test_unmanaged(self):
        d=self.root/'AI-STANDARD'/'CHAT-PROMPT'; d.mkdir(parents=True); (d/'SKILL.md').write_text('existing')
        with self.assertRaises(x.InstallError): self.plan()
    def test_modified_marker(self):
        self.agents.write_text(x.BEGIN+'\ncustom\n'+x.END)
        with self.assertRaises(x.InstallError): self.plan(['Project A'])
    def test_invalid_encoding(self):
        self.agents.write_bytes(b'\xff\xff')
        with self.assertRaises(x.InstallError): self.plan(['Project A'])
    def test_bundle_tamper(self):
        b=Path(self.t.name)/'bundle'; b.mkdir(); shutil.copytree(BASE/'prompts',b/'prompts'); shutil.copy2(BASE/'manifest.json',b/'manifest.json'); (b/'prompts'/'SKILL.md').write_text('tampered')
        with self.assertRaises(x.InstallError): x.load_bundle(b)
    def test_downgrade(self):
        p=self.plan(); x.apply(p); f=p['store']/x.STATE; m=json.loads(f.read_text()); m['version']='99.0'; f.write_text(json.dumps(m))
        with self.assertRaises(x.InstallError): self.plan()
    def test_symlink(self):
        outside=Path(self.t.name)/'outside'; outside.mkdir()
        try: (self.root/'GitHub'/'Link').symlink_to(outside,target_is_directory=True)
        except OSError: self.skipTest('Symlink unavailable')
        self.assertEqual(len(self.plan()['skipped']),1)
        with self.assertRaises(x.InstallError): self.plan(['Link'])
    def test_rollback(self):
        p=self.plan(['Project A']); old=x.atomic
        def fail(path,b):
            if path==self.agents and b!=self.original: raise OSError('injected')
            return old(path,b)
        with patch.object(x,'atomic',side_effect=fail):
            with self.assertRaises(x.InstallError): x.apply(p)
        self.assertEqual(self.agents.read_bytes(),self.original); self.assertFalse((p['store']/'SKILL.md').exists()); self.assertFalse((p['standard']/'.yty-install.lock').exists())
        self.assertTrue(len(self.plan(['Project A'])['changes'])>0)
    def test_changed_after_plan(self):
        p=self.plan(['Project A']); self.agents.write_text('new user edit')
        with self.assertRaises(x.InstallError): x.apply(p)
        self.assertEqual(self.agents.read_text(),'new user edit')
    def test_update_preserves_existing_rules(self):
        p=self.plan(['Project A']); x.apply(p); store=p['store']; f=store/'SKILL.md'; old=b'previous managed standard'; f.write_bytes(old)
        manifest=json.loads((store/x.STATE).read_text()); manifest['version']='2.0'; manifest['files']['SKILL.md']=x.sha(old); (store/x.STATE).write_bytes(x.json_bytes(manifest))
        existing=self.agents.read_bytes(); upd=self.plan(['Project A']); backup=x.apply(upd)
        self.assertEqual(f.read_bytes(),(BASE/'prompts'/'SKILL.md').read_bytes()); self.assertEqual(self.agents.read_bytes(),existing); self.assertEqual(len(self.plan(['Project A'])['changes']),0)
        journal=json.loads((backup/'journal.json').read_text()); rec=next(r for r in journal['changes'] if r['path']==str(f)); self.assertEqual((backup/rec['backup']).read_bytes(),old)
    def test_missing_managed_file(self):
        p=self.plan(); x.apply(p); (p['store']/'SKILL.md').unlink()
        with self.assertRaises(x.InstallError): self.plan()
    def test_refuse_managed_file_removal(self):
        p=self.plan(); x.apply(p); f=p['store']/x.STATE; m=json.loads(f.read_text()); m['files']['OLD.md']=x.sha(b'old'); f.write_bytes(x.json_bytes(m)); (p['store']/'OLD.md').write_bytes(b'old')
        with self.assertRaises(x.InstallError): self.plan()
        self.assertEqual((p['store']/'OLD.md').read_bytes(),b'old')
    def test_lock(self):
        p=self.plan(); p['standard'].mkdir(); lock=p['standard']/'.yty-install.lock'; lock.mkdir()
        with self.assertRaises(x.InstallError): x.apply(p)
        self.assertTrue(lock.exists())

    def test_nested_and_non_git_inventory(self):
        nested=self.root/'GitHub'/'Group'/'Project A'; nested.mkdir(parents=True); (nested/'.git').mkdir()
        standalone=self.root/'GitHub'/'Group'/'No Git'; standalone.mkdir(); (standalone/'pyproject.toml').write_text('[project]')
        docs=standalone/'docs'; docs.mkdir(); (docs/'CURRENT_HANDOFF.md').write_text('do not read')
        p=self.plan(); rows={r['id']:r for r in p['inventory']}
        self.assertEqual(set(rows),{'Project A','Project B','Group/Project A','Group/No Git'})
        self.assertEqual(rows['Group/No Git']['kind'],'NON_GIT'); self.assertIn('docs/CURRENT_HANDOFF.md',rows['Group/No Git']['documentation'])
        self.assertEqual(rows['Group/Project A']['assigned_ai'],'UNKNOWN'); self.assertFalse((self.root/'AI-STANDARD').exists())
        x.apply(self.plan(['Group/No Git','Group/Project A'])); self.assertTrue((standalone/'AGENTS.md').exists()); self.assertTrue((nested/'AGENTS.md').exists()); self.assertEqual(self.agents.read_bytes(),self.original)
        self.assertEqual(len(self.plan(['Group/No Git','Group/Project A'])['changes']),0)
    def test_nested_subproject_review(self):
        sub=self.repo/'components'/'app'; sub.mkdir(parents=True); (sub/'package.json').write_text('{}')
        nested=self.repo/'submodule'; nested.mkdir(); (nested/'.git').write_text('gitdir: elsewhere')
        p=self.plan(all=True); rows={r['id']:r for r in p['inventory']}
        self.assertTrue(rows['Project A/components/app']['review_required']); self.assertTrue(rows['Project A/submodule']['review_required'])
        self.assertNotIn(sub,p['selected']); self.assertNotIn(nested,p['selected']); x.apply(p)
        self.assertFalse((sub/'AGENTS.md').exists()); self.assertFalse((nested/'AGENTS.md').exists())
        x.apply(self.plan(['Project A/components/app'])); self.assertTrue((sub/'AGENTS.md').exists())
    def test_exclusions(self):
        for name in ['Archive','Secrets','node_modules','Backup_2025','.hidden','build','DockerDesktopData']:
            f=self.root/'GitHub'/name/'Ignored'; f.mkdir(parents=True); (f/'.git').mkdir()
        self.assertEqual(len(self.plan()['candidates']),2)
    def test_registry_and_new_project(self):
        p=self.plan(['Project A']); x.apply(p); f=p['registry']; r=json.loads(f.read_text()); rows={e['id']:e for e in r['projects']}
        self.assertEqual(rows['Project A']['standard_link_status'],'LINK_PRESENT_NOT_AI_VERIFIED'); self.assertEqual(rows['Project B']['standard_link_status'],'NOT_CONNECTED')
        n=self.root/'GitHub'/'New'; n.mkdir(); (n/'Cargo.toml').write_text('[package]'); q=self.plan(); self.assertIn(n,q['candidates']); x.apply(q)
        self.assertFalse((n/'AGENTS.md').exists()); self.assertEqual(len(json.loads(f.read_text())['projects']),3); self.assertEqual(len(self.plan()['changes']),0)
    def test_registry_drift(self):
        p=self.plan(); x.apply(p); p['registry'].write_text('user edit')
        with self.assertRaises(x.InstallError): self.plan()
        self.assertEqual(p['registry'].read_text(),'user edit')
    def test_unmanaged_registry(self):
        f=self.root/'AI-STANDARD'/x.REGISTRY; f.parent.mkdir(); f.write_text('existing')
        with self.assertRaises(x.InstallError): self.plan()
    def test_partial_inventory_blocks_all(self):
        with patch.object(x,'MAX_SCAN_DIRS',1):
            self.assertFalse(self.plan()['complete'])
            with self.assertRaises(x.InstallError): self.plan(all=True)
    def test_inventory_cli_is_read_only(self):
        with contextlib.redirect_stdout(io.StringIO()) as buf:
            self.assertEqual(x.main(['--root',str(self.root),'--inventory']),0)
        self.assertEqual(json.loads(buf.getvalue())['count'],2); self.assertFalse((self.root/'AI-STANDARD').exists())
    def test_docs_only_requires_review(self):
        n=self.root/'GitHub'/'DocsProject'; n.mkdir(); (n/'SKILL.md').write_text('existing')
        p=self.plan(all=True); r=next(r for r in p['inventory'] if r['id']=='DocsProject'); self.assertTrue(r['review_required']); self.assertNotIn(n,p['selected'])
    def test_registry_missing_blocks_update(self):
        p=self.plan(); x.apply(p); p['registry'].unlink()
        with self.assertRaises(x.InstallError): self.plan()

if __name__=='__main__': unittest.main(verbosity=2)
