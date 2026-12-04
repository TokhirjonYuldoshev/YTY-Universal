#!/usr/bin/env python3
"""YTY v4 structural validator; read-only by default. --fix and --update-checksums write only the selected staging catalog."""
import argparse, hashlib, re, sys
from pathlib import Path
VERSION='4.2.1'
BEGIN='<!-- COMMON_RULES:BEGIN -->'; END='<!-- COMMON_RULES:END -->'
PAT=re.compile(re.escape(BEGIN)+r'\n(.*?)\n'+re.escape(END),re.S)
CORE={'SKILL.md','YTY_MASTER_AI_PROJECT_PROTOCOL.md','PROMPT_ROUTER.md','PROMPT_INDEX.md','COMMON_RULES.md','GLOSSARY.md','PROMPT_LITE.md','CHANGELOG.md','CHECKSUMS.md','check_catalog.py','capability_engine.py','CAPABILITY_ENGINE.md','ADAPTIVE_MODES.md','UNIVERSAL_AI_ADAPTERS.md','UNIVERSAL_FALLBACK.md','PLATFORM_INDEPENDENCE.md','COMPATIBILITY_MATRIX.md','NATIVE_AI_ADAPTERS.md','ORCHESTRATOR_CONTRACT.md','adapter_engine.py','reliability_engine.py','RELIABILITY_CONTRACT.md'}
LEGACY={'01_MASTER_AUTOPILOT_ENGINEERING.md','02_FULL_CONTEXT_MIGRATION.md','03_MASTER_AI_DEVELOPER_TRANSFER.md'}
LEGACY_SHA={'01_MASTER_AUTOPILOT_ENGINEERING.md':'6e62c907b62fc41e02c621d4839e4c533020216b3d6c622b553d1e682e27d6d4','02_FULL_CONTEXT_MIGRATION.md':'4f492775cdabe5334a2dd82b676f9ae7c592cdfc8ad36b8aa6a24c1e66744bb6','03_MASTER_AI_DEVELOPER_TRANSFER.md':'dbb57d87ea1424ddc62490f9a961d44e5c00b3fa26f8cbfe1aa77c1842e32d8f'}

def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def main(argv=None):
    ap=argparse.ArgumentParser(description=__doc__); ap.add_argument('--root',type=Path,default=Path(__file__).resolve().parent);ap.add_argument('--fix',action='store_true');ap.add_argument('--update-checksums',action='store_true');a=ap.parse_args(argv)
    root=a.root.absolute();errors=[]
    if not root.is_dir() or root.is_symlink(): print('Invalid catalog');return 1
    paths={p.name:p for p in root.iterdir() if p.suffix in ('.md','.py')}
    if any(p.is_symlink() or not p.is_file() for p in paths.values()):print('Unsafe catalog entry');return 1
    try: docs={n:p.read_text(encoding='utf-8') for n,p in paths.items()}
    except (OSError,UnicodeError) as e: print(e);return 1
    if CORE-set(docs):print('Missing core:',sorted(CORE-set(docs)));return 1
    numbered=sorted(n for n in docs if re.match(r'^\d\d_',n));mods=sorted(n for n in docs if n.startswith('MASTER_') and n.endswith('.md'))
    if sorted(int(n[:2]) for n in numbered)!=list(range(1,62)):errors.append('Number sequence 01–61 invalid')
    if len(mods)!=10 or len(docs)!=93:errors.append('Expected 10 modules and 93 catalog files')
    if set(docs)!=(CORE|set(numbered)|set(mods)):errors.append('Unexpected catalog file')
    idx=docs['PROMPT_INDEX.md'];q=docs['04_YTY_QUICK_COMMANDS.md'];router=docs['PROMPT_ROUTER.md'];lite=docs['PROMPT_LITE.md'];skill=docs['SKILL.md']
    rows=re.findall(r'^\| `(\d\d_[^`]+\.md)` \| `([^`]+)` \|',idx,re.M)
    if sorted(n for n,m in rows)!=numbered or len(set(m for n,m in rows))!=len(rows):errors.append('Index filenames/modes mismatch or duplicate')
    counts=re.search(r'<!-- COUNTS numbered=(\d+) modules=(\d+) total=(\d+) commands=(\d+) -->',idx)
    actual=(len(numbered),len(mods),len(docs),len(re.findall(r'^### ',q,re.M)))
    if not counts or tuple(map(int,counts.groups()))!=actual or actual!=(61,10,93,66):errors.append(f'Counts mismatch: {actual}')
    for n,m in rows:
        if n not in skill:errors.append(f'SKILL missing {n}')
        if f'`{m}`' not in router or f'`{m}`' not in lite:errors.append(f'Route/LITE missing {m}')
        if n not in router:errors.append(f'Router missing {n}')
        if int(n[:2])>=5 and not re.search(r'^### '+n[:2]+r'\. '+re.escape(m)+r'\s*$',q,re.M):errors.append(f'Command missing or wrong number: {n}/{m}')
    for n in mods:
        if n not in idx or n not in skill:errors.append(f'Module missing in index/SKILL: {n}')
    for n in ['PROMPT_INDEX.md','PROMPT_ROUTER.md','YTY_MASTER_AI_PROJECT_PROTOCOL.md','04_YTY_QUICK_COMMANDS.md','COMMON_RULES.md','GLOSSARY.md','PROMPT_LITE.md']:
        if f'v{VERSION}' not in docs[n].splitlines()[0]:errors.append(f'Wrong version: {n}')
    if f'version: {VERSION}' not in skill:errors.append('Wrong SKILL version')
    universal={'CAPABILITY_ENGINE.md','ADAPTIVE_MODES.md','UNIVERSAL_AI_ADAPTERS.md','UNIVERSAL_FALLBACK.md','PLATFORM_INDEPENDENCE.md','COMPATIBILITY_MATRIX.md','capability_engine.py'}
    universal |= {'NATIVE_AI_ADAPTERS.md','ORCHESTRATOR_CONTRACT.md','adapter_engine.py','reliability_engine.py','RELIABILITY_CONTRACT.md'}
    for n in sorted(universal):
        if n not in idx or n not in skill or n not in router:errors.append(f'Universal reference missing: {n}')
    for n in universal-{'capability_engine.py','adapter_engine.py','reliability_engine.py'}:
        if f'v{VERSION}' not in docs[n].splitlines()[0]:errors.append(f'Wrong universal version: {n}')
    for mode in ('FULL','STANDARD','LITE','LOCAL','OFFLINE','CHAT_ONLY','AGENT','MULTI_AGENT'):
        if mode not in docs['ADAPTIVE_MODES.md']:errors.append(f'Missing adaptive mode {mode}')
    if dict(rows).get('55_MASTER_AUTO_INSTALLER.md')!='AUTO-INSTALLER':errors.append('Installer ID 55 lost')
    nums=re.findall(r'^## (\d+)\. ',docs['YTY_MASTER_AI_PROJECT_PROTOCOL.md'],re.M)
    if len(nums)!=len(set(nums)):errors.append('Repeated protocol section numbers')
    for n,h in LEGACY_SHA.items():
        if n not in paths or sha(paths[n])!=h:errors.append(f'Legacy base drift: {n}')
    # Only catalog refs: project-local README/AGENTS, installer scripts/manifest are intentionally external.
    for n,t in docs.items():
        if not n.endswith('.md') or n=='CHANGELOG.md':continue
        for ref in re.findall(r'`((?:\d\d_[A-Z0-9_]+|MASTER_[A-Z0-9_]+|PROMPT_[A-Z0-9_]+|COMMON_RULES|GLOSSARY|CHECKSUMS|CHANGELOG|YTY_MASTER_AI_PROJECT_PROTOCOL|check_catalog|capability_engine|CAPABILITY_ENGINE|ADAPTIVE_MODES|UNIVERSAL_AI_ADAPTERS|UNIVERSAL_FALLBACK|PLATFORM_INDEPENDENCE|COMPATIBILITY_MATRIX|NATIVE_AI_ADAPTERS|ORCHESTRATOR_CONTRACT|adapter_engine|reliability_engine|RELIABILITY_CONTRACT)\.(?:md|py))`',t):
            if ref not in paths:errors.append(f'{n}: broken catalog ref {ref}')
    common=docs['COMMON_RULES.md'];cm=PAT.findall(common)
    targets=[n for n in numbered if int(n[:2])>=5]+mods+['PROMPT_LITE.md']
    if len(cm)!=1 or common.count(BEGIN)!=1 or common.count(END)!=1:errors.append('Malformed source common block')
    else:
        for n in targets:
            t=docs[n];ms=PAT.findall(t)
            if len(ms)!=1 or t.count(BEGIN)!=1 or t.count(END)!=1:errors.append(f'Malformed common block: {n}')
            elif ms[0]!=cm[0]:
                if a.fix:
                    docs[n]=PAT.sub(lambda _:BEGIN+'\n'+cm[0]+'\n'+END,t,count=1)
                else:errors.append(f'Common block drift: {n}')
    for word in ['READY','NOT_STARTED','PLANNED','IN_PROGRESS','CLAIMED','IMPLEMENTED','VERIFIED','DONE','BLOCKED','CANCELLED','PREPARED_NOT_SENT','SENT_NOT_VERIFIED','PARTIAL','FAILED','UNKNOWN','NOT_RUN','NO_ACCESS']:
        if f'`{word}`' not in docs['GLOSSARY.md']:errors.append('Missing glossary state '+word)
    if 'двукратном превышении' in common or 'бюджет не превышай' not in common:errors.append('Budget rule conflict')
    if errors:print('\n'.join(errors));return 1
    if a.fix:
        for n in targets:
            if paths[n].read_text(encoding='utf-8')!=docs[n]:paths[n].write_text(docs[n],encoding='utf-8',newline='\n')
    sums={n:sha(p) for n,p in sorted(paths.items()) if n!='CHECKSUMS.md'}
    if a.update_checksums:
        paths['CHECKSUMS.md'].write_text('# CHECKSUMS v4.2.1\n\nSHA-256 каталога (кроме самого CHECKSUMS). Не доказывает происхождение файла. Обновлять только проверенный staging.\n\n| Файл | SHA-256 |\n|---|---|\n'+''.join(f'| `{n}` | `{h}` |\n' for n,h in sums.items()),encoding='utf-8',newline='\n')
    else:
        entries=re.findall(r'^\| `([^`]+)` \| `([0-9a-f]{64})` \|$',docs['CHECKSUMS.md'],re.M)
        if len(entries)!=len(sums) or dict(entries)!=sums:print('Checksum mismatch; do not bless unknown changes');return 1
    print(f'OK: {len(docs)} catalog files, {len(numbered)} numbered, {len(mods)} modules, {actual[3]} commands, {len(sums)} SHA-256. Structural checks only.');return 0
if __name__=='__main__':sys.exit(main())
