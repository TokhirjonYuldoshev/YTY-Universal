#!/usr/bin/env python3
"""YTY local standard installer. Standard library only; no network or shell actions."""
import argparse, hashlib, json, os, re, shutil, stat, sys, tempfile, uuid
from pathlib import Path

VERSION = '4.2.1'
DEFAULT_ROOT = r'D:\SSD-HDD\QA\YTY_Project'
BEGIN = '<!-- YTY-MASTER-STANDARD:BEGIN -->'
END = '<!-- YTY-MASTER-STANDARD:END -->'
STATE = '.yty-install.json'
MAX_BYTES = 4 * 1024 * 1024
REGISTRY = 'PROJECT_REGISTRY.json'
MAX_SCAN_DIRS = 50000
MAX_DEPTH = 64
EXCLUDE = frozenset('archive archives backup backups secrets secret credentials dockerdesktopdata node_modules vendor packages bin obj build dist out target coverage cache caches venv env .venv .git .hg .svn .idea .vs __pycache__ testresults installer-backups windows system32'.split())
MANIFESTS = frozenset('pyproject.toml setup.py setup.cfg requirements.txt package.json cargo.toml go.mod pubspec.yaml pom.xml build.gradle build.gradle.kts settings.gradle settings.gradle.kts composer.json gemfile cmakelists.txt makefile platformio.ini mix.exs project.godot deno.json deno.jsonc angular.json manage.py'.split())

class InstallError(Exception): pass

def sha(b): return hashlib.sha256(b).hexdigest()

def exists(p): return os.path.lexists(p)

def guard(p):
    if p.anchor and not p.is_absolute():
        raise InstallError('Drive-relative or rooted path refused')
    # Reject ambiguous Windows path syntax on every platform. Root drive is exempt.
    if str(p).startswith(('\\\\?\\', '\\\\.\\')):
        raise InstallError('Device path refused')
    for component in p.parts[1:] if p.anchor else p.parts:
        if component in ('.','..') or any(ord(c)<32 or c in ':<>|?*"' for c in component) or component.endswith((' ','.')) or re.fullmatch(r'(?i)(CON|PRN|AUX|NUL|COM[1-9¹²³]|LPT[1-9¹²³])(?:\..*)?',component):
            raise InstallError('Unsafe path component')

    """Refuse symlinks/junctions/reparse points in any existing ancestor."""
    for q in [*reversed(p.parents), p]:
        if exists(q):
            s = q.lstat()
            if stat.S_ISLNK(s.st_mode) or getattr(s, 'st_file_attributes', 0) & 0x400:
                raise InstallError(f'Link/reparse point refused: {q}')
    return p

def absolute(path):
    return guard(Path(os.path.abspath(guard(Path(path)))))


def read(p):
    guard(p)
    if not p.is_file() or p.stat().st_size > MAX_BYTES or p.stat().st_nlink != 1:
        raise InstallError(f'Not a regular bounded file: {p}')
    initial = p.lstat()
    fd = os.open(p, os.O_RDONLY | getattr(os,'O_NOFOLLOW',0) | getattr(os,'O_NONBLOCK',0) | getattr(os,'O_BINARY',0))
    with os.fdopen(fd,'rb') as handle:
        actual=os.fstat(handle.fileno())
        if not stat.S_ISREG(actual.st_mode) or actual.st_nlink!=1 or (initial.st_dev,initial.st_ino)!=(actual.st_dev,actual.st_ino):
            raise InstallError('Unsafe file identity')
        data=handle.read(MAX_BYTES+1)
        final=os.fstat(handle.fileno())
        if len(data)>MAX_BYTES or (actual.st_size,actual.st_mtime_ns,actual.st_ctime_ns)!=(final.st_size,final.st_mtime_ns,final.st_ctime_ns):
            raise InstallError('File changed during read or exceeds size limit')
        return data

def prior(p): return read(p) if exists(p) else None

def json_bytes(d): return (json.dumps(d, ensure_ascii=False, indent=2, sort_keys=True)+'\n').encode('utf-8')

def valid_manifest(d):
    if not isinstance(d,dict) or not isinstance(d.get('version'),str) or not re.fullmatch(r'\d+\.\d+(?:\.\d+)?',d['version']):
        raise InstallError('Invalid manifest version')
    f=d.get('files')
    if not isinstance(f,dict) or not f or 'SKILL.md' not in f: raise InstallError('Invalid manifest files')
    if any(not (re.fullmatch(r'[A-Z0-9_]+\.md', k) or k in ('check_catalog.py','capability_engine.py','adapter_engine.py','reliability_engine.py')) or not re.fullmatch(r'[0-9a-f]{64}',v) for k,v in f.items()): raise InstallError('Unsafe manifest entry')
    if len({k.casefold() for k in f})!=len(f): raise InstallError('Duplicate manifest names')
    return d

def ver(s): return tuple(int(x) for x in s.split('.'))

def load_bundle(base):
    m=valid_manifest(json.loads(read(base/'manifest.json')))
    if m['version']!=VERSION: raise InstallError('Installer/bundle version mismatch')
    folder=guard(base/'prompts')
    if {p.name for p in folder.iterdir()}!=set(m['files']): raise InstallError('Bundle file set mismatch')
    data={n:read(folder/n) for n in m['files']}
    if any(sha(b)!=m['files'][n] for n,b in data.items()): raise InstallError('Bundle SHA-256 mismatch')
    return m,data

def repo(p):
    guard(p)
    if not p.is_dir(): return False
    g=p/'.git'
    guard(g)
    return g.is_dir() or g.is_file()

def project_id(p, gh): return p.relative_to(gh).as_posix()

def excluded(name):
    n=name.casefold()
    return (n.startswith('.') or n in EXCLUDE or bool(re.search(r'(^|[-_ .])(backups?|archives?|secrets?|credentials|snapshots?)([-_ .]|$)',n)))

def discover(root):
    """Bounded filesystem inventory; no external commands or traversal through links."""
    candidates=[]; skipped=[]; info={}; complete=True
    gh=guard(root/'GitHub')
    if not gh.is_dir(): raise InstallError(f'Project directory does not exist: {gh}')
    stack=[(gh,None,0)]; scanned=0
    while stack:
        folder, parent, depth=stack.pop()
        scanned+=1
        if scanned>MAX_SCAN_DIRS:
            skipped.append('LIMIT: directory count exceeded'); complete=False; break
        if depth>MAX_DEPTH:
            skipped.append(f'LIMIT: depth exceeded: {folder}'); complete=False; continue
        try:
            guard(folder)
            entries=sorted(folder.iterdir(),key=lambda x:x.name.casefold())
            safe_files=[]; children=[]; isgit=False
            for e in entries:
                if e.name=='.git':
                    try: isgit=repo(folder)
                    except InstallError as ex: skipped.append(str(ex)); complete=False
                    continue
                if excluded(e.name): continue
                try:
                    # Do not follow links, including directory junctions on Windows.
                    st=e.lstat()
                    if stat.S_ISLNK(st.st_mode) or getattr(st,'st_file_attributes',0)&0x400:
                        skipped.append(f'Link/reparse point refused: {e}'); continue
                    if stat.S_ISDIR(st.st_mode): children.append(e)
                    elif stat.S_ISREG(st.st_mode): safe_files.append(e)
                except OSError as ex:
                    skipped.append(f'UNREADABLE: {e}: {ex}'); complete=False
            names=[e.name for e in safe_files]
            markers=[n for n in names if n.casefold() in MANIFESTS or n.casefold().endswith(('.sln','.slnx','.csproj','.fsproj','.vbproj','.xcodeproj','.uproject'))]
            docs=[e for e in safe_files if e.name.casefold() in ('agents.md','agents.override.md','skill.md') or ('current' in e.name.casefold() or 'handoff' in e.name.casefold()) and e.suffix.casefold() in ('.md','.txt')]
            owner=parent
            # Project docs alone can identify a candidate but never automatically authorize writing.
            doc_root=any(e.name.casefold() in ('agents.md','skill.md') for e in docs)
            if folder!=gh and (isgit or markers or (doc_root and parent is None)):
                owner=folder; candidates.append(folder)
                info[folder]={'id':project_id(folder,gh),'kind':'GIT' if isgit else 'NON_GIT',
                    'markers':(['.git'] if isgit else [])+markers,
                    'parent_project':project_id(parent,gh) if parent else None,
                    'review_required':bool(parent) or (not isgit and not markers),
                    'documentation':[], 'assigned_ai':'UNKNOWN', 'ai_read_status':'NOT_VERIFIED'}
            if owner is not None:
                info[owner]['documentation'].extend(e.relative_to(owner).as_posix() for e in docs)
            for child in reversed(children): stack.append((child,owner,depth+1))
        except (OSError,InstallError) as e:
            skipped.append(f'UNREADABLE: {folder}: {e}'); complete=False
    candidates.sort(key=lambda p:project_id(p,gh).casefold())
    for p in candidates: info[p]['documentation']=sorted(set(info[p]['documentation']))
    return candidates,skipped,info,complete

def inventory_entry(p, info, store, planned=None, planned_name=None):
    item=dict(info[p]); item['path']=str(p)
    try:
        if exists(p/'AGENTS.override.md'): status='OVERRIDE_REVIEW'
        else:
            raw=prior(p/'AGENTS.md') if planned is None else planned
            if not raw: status='NOT_CONNECTED'
            elif merge_agents(raw,store)==raw: status='LINK_PRESENT_NOT_AI_VERIFIED'
            else: status='NOT_CONNECTED'
    except (InstallError,OSError,ValueError): status='CONFLICT_REVIEW'
    item['standard_link_status']=status
    if planned_name is not None and planned_name not in item['documentation']:
        item['documentation']=sorted(item['documentation']+[planned_name])
    return item

def detect_tools():
    # PATH discovery only, no execution or global config reads.
    return {n:shutil.which(n) or 'NOT_DETECTED_ON_PATH' for n in ('codex','antigravity','opencode','claude','gemini','git')}

def managed_block(store):
    return '\n'.join([BEGIN,'## YTY Master Prompt System (локальный общий стандарт)',
        f'Общий каталог инструкций: `{store.as_posix()}`.',
        'Перед работой прочитай `SKILL.md`, `PROMPT_ROUTER.md`, `PROMPT_INDEX.md` и `YTY_MASTER_AI_PROJECT_PROTOCOL.md` в этом каталоге. Выбирай только профильные файлы по смыслу задачи. Если путь недоступен, сообщи NO_ACCESS; не обходи sandbox.',
        'Восстанови актуальный CURRENT/HANDOFF и утверждённый scope именно этого проекта. Сохраняй существующие инструкции и приоритет действующих ограничений. Не расширяй полномочия, не считай автоматизацию разрешением на push/merge, публикацию, серверы, VPN, секреты или расходы.',
        'В разрешённой разработке: IMPLEMENT → TEST → FIX → VERIFY → DOCUMENT → DONE → NEXT. Не повторяй завершённое; аудит/статус/ревью по умолчанию read-only. При блокере сохраняй checkpoint. Не имитируй исполнение или фоновую работу.',END])

def merge_agents(old,store):
    raw=old or b''
    try: text=raw.decode('utf-8-sig')
    except UnicodeDecodeError: raise InstallError('AGENTS.md not UTF-8; manual review required')
    bom=b'\xef\xbb\xbf' if raw.startswith(b'\xef\xbb\xbf') else b''
    nl='\r\n' if '\r\n' in text else '\n'
    block=managed_block(store).replace('\n',nl)
    counts=(text.count(BEGIN),text.count(END))
    if counts==(0,0):
        if text and not text.endswith(('\n','\r')): text+=nl
        if text: text+=nl
        return bom+(text+block+nl).encode('utf-8')
    if counts!=(1,1): raise InstallError('Duplicate or damaged managed markers; manual review required')
    a=text.index(BEGIN); b=text.index(END)+len(END)
    if b<a or text[a:b]!=block: raise InstallError('Managed block differs; preserve it for manual review')
    return raw

def build_plan(root,base,projects=(),all_projects=False):
    root=absolute(root)
    if not root.is_dir(): raise InstallError(f'Root does not exist: {root}')
    candidates,skipped,info,complete=discover(root)
    gh=root/'GitHub'
    known={project_id(p,gh):p for p in candidates}
    if projects and all_projects: raise InstallError('Use --project or --all-projects, not both')
    if any(n not in known for n in projects): raise InstallError('Unknown project; use names from discovery')
    if all_projects and not complete: raise InstallError('Incomplete inventory; resolve scan errors before --all-projects')
    selected=[p for p in candidates if not info[p]['review_required']] if all_projects else [known[n] for n in dict.fromkeys(projects)]
    standard=guard(root/'AI-STANDARD'); store=guard(standard/'CHAT-PROMPT')
    m,data=load_bundle(base)
    state_raw=prior(store/STATE)
    old=valid_manifest(json.loads(state_raw)) if state_raw else None
    if old and ver(old['version'])>ver(m['version']): raise InstallError('Downgrade refused')
    if old and not set(old['files']).issubset(data): raise InstallError('Update removes managed files; manual review required')
    changes=[]
    if store.exists() and not old and any(store.iterdir()):
        raise InstallError('Existing unmanaged standard directory; no automatic overwrite')
    for name,new in data.items():
        p=store/name; before=prior(p)
        if old and name in old['files'] and (before is None or sha(before)!=old['files'][name]): raise InstallError(f'Local drift: {p}')
        if before is not None and (not old or name not in old['files']) and before!=new: raise InstallError(f'Unmanaged collision: {p}')
        if before!=new: changes.append((p,before,new))
    planned_agents={}
    for p in selected:
        if exists(p/'AGENTS.override.md'): raise InstallError(f'AGENTS.override.md present: {p}; review required')
        f=p/'AGENTS.md'
        aliases=[name for name in info[p]['documentation'] if name.casefold()=='agents.md']
        if os.name=='nt' and aliases:
            if len(aliases)!=1 or not exists(f) or not os.path.samefile(f,p/aliases[0]):
                raise InstallError(f'Conflicting AGENTS.md casing: {p}')
            f=p/aliases[0]
        before=prior(f); after=merge_agents(before,store)
        planned_agents[p]=(after,f.name)
        if before!=after: changes.append((f,before,after))
    registry_path=guard(standard/REGISTRY); old_registry=prior(registry_path)
    if old_registry is not None and (not old or old.get('registry_sha256')!=sha(old_registry)):
        raise InstallError(f'Unmanaged or modified registry: {registry_path}; preserve for review')
    if old and old.get('registry_sha256') and old_registry is None:
        raise InstallError(f'Missing managed registry: {registry_path}')
    # Registry is a current inventory, not a source of permissions or assignment truth.
    # Preserve an existing registry if the scan is partial rather than publishing a false complete list.
    current_inventory=[inventory_entry(p,info,store) for p in candidates]
    inventory=[inventory_entry(p,info,store,*planned_agents.get(p,())) for p in candidates]
    registry={'schema':1,'generated_by':'YTY_AUTO_INSTALLER','version':VERSION,'project_root':str(gh),
              'complete':complete,'projects':inventory,'skipped':skipped}
    if not complete and old_registry is not None:
        new_registry=old_registry
    else: new_registry=json_bytes(registry)
    if len(new_registry)>MAX_BYTES: raise InstallError('Registry exceeds safe size limit; review inventory')
    if new_registry!=old_registry: changes.append((registry_path,old_registry,new_registry))
    newstate=json_bytes(dict(m,registry_sha256=sha(new_registry)))
    if state_raw!=newstate: changes.append((store/STATE,state_raw,newstate))
    return {'root':root,'standard':standard,'store':store,'candidates':candidates,'selected':selected,'skipped':skipped,'changes':changes,'manifest':m,
            'inventory':current_inventory,'planned_inventory':inventory,'complete':complete,'registry':registry_path}

def atomic(p,b):
    guard(p); p.parent.mkdir(parents=True,exist_ok=True); guard(p)
    fd,tmp=tempfile.mkstemp(prefix='.yty-tmp-',dir=p.parent)
    try:
        if exists(p): os.chmod(tmp,stat.S_IMODE(p.stat().st_mode))
        with os.fdopen(fd,'wb') as f: f.write(b); f.flush(); os.fsync(f.fileno())
        os.replace(tmp,p)
    finally:
        if os.path.exists(tmp): os.unlink(tmp)

def apply(plan):
    changes=plan['changes']
    if not changes: return None
    standard=guard(plan['standard']); standard.mkdir(parents=True,exist_ok=True)
    lock=guard(standard/'.yty-install.lock')
    try: lock.mkdir()
    except FileExistsError: raise InstallError(f'Install locked; inspect previous run: {lock}')
    completed=[]; backup=None; project_locks=[]; retain_lock=False
    try:
        for project in sorted(plan['selected'],key=lambda p:str(p).casefold()):
            plock=guard(project/'.yty-native.lock')
            plock.mkdir(); project_locks.append(plock)
        for p,before,_ in changes:
            if prior(p)!=before: raise InstallError(f'Changed since plan: {p}')
        backup=guard(standard/'installer-backups'/uuid.uuid4().hex); backup.mkdir(parents=True)
        journal=[]
        for i,(p,before,after) in enumerate(changes):
            record={'path':str(p),'before_sha256':sha(before) if before is not None else None,'after_sha256':sha(after),'backup':f'{i:03}.bak' if before is not None else None}
            if before is not None: atomic(backup/record['backup'],before)
            journal.append(record)
        atomic(backup/'journal.json',json_bytes({'status':'PREPARED','changes':journal}))
        for p,before,after in changes:
            if prior(p)!=before: raise InstallError(f'Concurrent modification: {p}')
            completed.append((p,before,after)); atomic(p,after)
            if read(p)!=after: raise InstallError(f'Write verification failed: {p}')
        atomic(backup/'journal.json',json_bytes({'status':'VERIFIED','changes':journal}))
        return backup
    except Exception as e:
        failures=[]
        for p,before,after in reversed(completed):
            try:
                current=prior(p)
                if current==before: continue
                if current!=after: raise InstallError('Concurrent modification; rollback skipped')
                if before is None: p.unlink()  # Only this run's own newly created file.
                else: atomic(p,before)
            except Exception as exc: failures.append(f'{p}: {exc}')
        # A hard process interruption may leave PREPARED journal/lock; never auto-delete stale lock.
        retain_lock=bool(failures)
        if backup and exists(backup/'journal.json'):
            try: atomic(backup/'failure.json',json_bytes({'status':'ROLLBACK_PARTIAL' if failures else 'ROLLED_BACK','error':str(e),'failures':failures}))
            except Exception: retain_lock=True
        raise InstallError(f'Apply failed: {e}; rollback issues: {failures}; backup: {backup}') from e
    finally:
        if not retain_lock:
            for plock in reversed(project_locks): plock.rmdir()
            lock.rmdir()

def main(argv=None):
    if sys.version_info < (3, 10):
        print("BLOCKED: Python 3.10+ required", file=sys.stderr); return 1
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--root',default=DEFAULT_ROOT)
    p.add_argument('--project',action='append',default=[],help='Exact discovered relative project ID, e.g. Group/Project; repeatable')
    p.add_argument('--all-projects',action='store_true',help='Select eligible discovered roots; review nested/ambiguous candidates separately')
    p.add_argument('--apply',action='store_true',help='Apply planned local changes; otherwise read-only')
    p.add_argument('--inventory',action='store_true',help='Read-only project inventory, even if installer plan is blocked')
    args=p.parse_args(argv)
    try:
        if args.inventory:
            if args.apply or args.project or args.all_projects: raise InstallError('--inventory is read-only and cannot be combined with selection/apply')
            root=absolute(args.root); c,sk,info,complete=discover(root); store=guard(root/'AI-STANDARD'/'CHAT-PROMPT')
            print(json.dumps({'mode':'INVENTORY_ONLY','version':VERSION,'project_root':str(root/'GitHub'),'complete':complete,'count':len(c),'projects':[inventory_entry(p,info,store) for p in c],'skipped':sk,'tools_on_path':detect_tools()},indent=2)); return 0 if complete else 2
        plan=build_plan(args.root,Path(__file__).resolve().parent,args.project,args.all_projects)
        report={'mode':'APPLY' if args.apply else 'PLAN_ONLY','version':VERSION,'store':str(plan['store']),'tools_on_path':detect_tools(),'discovered':[project_id(x,plan['root']/'GitHub') for x in plan['candidates']],'selected':[project_id(x,plan['root']/'GitHub') for x in plan['selected']],'inventory':plan['inventory'],'complete':plan['complete'],'registry':str(plan['registry']),'skipped':plan['skipped'],'changes':[str(x[0]) for x in plan['changes']]}
        if args.apply:
            backup=apply(plan); report.update(status='VERIFIED' if backup else 'NO_CHANGES',backup=str(backup) if backup else None,agent_activation='NOT_VERIFIED_IN_AGENT_SESSION',inventory=plan['planned_inventory'] if backup else plan['inventory'])
        else: report['status']='PLAN_ONLY'
        print(json.dumps(report,indent=2)); return 0
    except (InstallError,OSError,ValueError,TypeError) as e:
        print(f'BLOCKED: {e}',file=sys.stderr); return 1

if __name__=='__main__':
    sys.exit(main())
