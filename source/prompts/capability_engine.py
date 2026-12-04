#!/usr/bin/env python3
"""Classify supplied capability evidence; never probe, grant permissions or dispatch."""
import argparse
import json
import platform
import shutil
import sys
from pathlib import Path

if __name__ == "__main__":
    sys.dont_write_bytecode = True

from reliability_engine import read_artifact

VERSION = '4.2.1'
CAPABILITIES = ('file_read','file_write','terminal','code_execution','browser','computer_control','internet_search','mcp','api','persistent_memory','git','github','delegate','background')
STATES = {'AVAILABLE','UNAVAILABLE','UNKNOWN'}
MAX_BYTES = 128 * 1024


def classify(profile):
    if not isinstance(profile, dict) or type(profile.get('schema', 1)) is not int or profile.get('schema', 1) != 1:
        raise ValueError('Expected profile schema 1')
    if set(profile) - {'schema','context','locality','network','quota','capabilities'}:
        raise ValueError('Unknown profile field')
    choices = {'context': {'FULL','STANDARD','LITE','UNKNOWN'}, 'locality': {'LOCAL','CLOUD','UNKNOWN'}, 'network': {'ONLINE','OFFLINE','UNKNOWN'}, 'quota': {'AVAILABLE','EXHAUSTED','UNKNOWN'}}
    values = {k: profile.get(k,'UNKNOWN') for k in choices}
    for k,v in values.items():
        if not isinstance(v,str) or v not in choices[k]: raise ValueError(f'Invalid {k}')
    supplied = profile.get('capabilities',{})
    if not isinstance(supplied,dict) or set(supplied)-set(CAPABILITIES): raise ValueError('Invalid capability names')
    states = {}
    for name in CAPABILITIES:
        item = supplied.get(name,{'state':'UNKNOWN'})
        if not isinstance(item,dict) or set(item)-{'state','evidence'}: raise ValueError(f'Invalid {name}')
        state = item.get('state','UNKNOWN'); evidence = item.get('evidence','')
        if not isinstance(state,str) or state not in STATES or not isinstance(evidence,str) or len(evidence)>1000:
            raise ValueError(f'Invalid capability state/evidence: {name}')
        if state == 'AVAILABLE' and not evidence.strip(): state = 'UNKNOWN'
        states[name] = state
    if values['network']=='OFFLINE':
        states['internet_search'] = 'UNAVAILABLE'
    modes = [values['context'] if values['context']!='UNKNOWN' else 'STANDARD']
    if values['quota']=='EXHAUSTED': modes.append('CHAT_ONLY')
    elif states['delegate']=='AVAILABLE': modes.append('MULTI_AGENT')
    elif any(states[k]=='AVAILABLE' for k in ('file_write','terminal','code_execution','computer_control')): modes.append('AGENT')
    else: modes.append('CHAT_ONLY')
    if values['locality']=='LOCAL': modes.append('LOCAL')
    if values['network']=='OFFLINE': modes.append('OFFLINE')
    if values['quota']=='EXHAUSTED': modes.append('QUOTA_EXHAUSTED')
    return {'schema':1,'version':VERSION,'modes':modes,'capabilities':states,'permissions':'NOT_EVALUATED','evidence_status':'SUPPLIED_NOT_INDEPENDENTLY_VERIFIED','network_policy':'NO_NETWORK' if 'OFFLINE' in modes else 'CHECK_SCOPE_AND_ACCESS','fallback_required':[k for k,v in states.items() if v!='AVAILABLE']}


def portable_instructions(folder, context):
    core_bytes = read_artifact(folder, 'PROMPT_LITE.md')
    if len(core_bytes) > MAX_BYTES:
        raise ValueError('PROMPT_LITE exceeds the byte limit')
    core = core_bytes.decode('utf-8')
    if context == 'LITE':
        essentials, boundary, _ = core.partition('\n## Режимы\n')
        if not boundary:
            raise ValueError('Missing compact instruction boundary')
        return essentials.rstrip() + '\n\nRequest the selected task instructions when needed.'
    if context == 'STANDARD':
        return core
    if context != 'FULL':
        raise ValueError('Unknown portable context mode')
    sections = [core]
    for name in ('YTY_MASTER_AI_PROJECT_PROTOCOL.md', 'PROMPT_ROUTER.md'):
        text = read_artifact(folder, name).decode('utf-8')
        sections.append(f'\n---\n{name}\n\n{text}')
    combined = '\n'.join(sections)
    if len(combined.encode('utf-8')) > MAX_BYTES:
        raise ValueError('FULL portable instructions exceed the byte limit')
    return combined


def adapter_text(kind, result, store=None, catalog=None):
    """Return text only, no file writes or external delivery."""
    header = ('YTY UNIVERSAL v4.2.1 — ONE STANDARD — ANY AI — ANY PROJECT — ANY PLATFORM.\n'
              'Suggested modes: '+', '.join(result['modes'])+'. Supplied profile is not independently verified.\n'
              'Verify actual capabilities and permissions separately; never simulate execution, exceed scope, budget, or system restrictions.\n'
              'Identify the exact project and current checkpoint. A read-only request is not authorization to modify anything.\n')
    if 'QUOTA_EXHAUSTED' in result['modes']:
        header += ('Quota exhausted. Pause model calls and automatic delegation. '
                   'Preserve the current checkpoint and wait for verified quota or owner-approved reassignment.\n')
    if kind == 'file':
        if not isinstance(store,str) or not store.strip() or len(store)>1024 or any(ord(c)<32 or c=='`' for c in store): raise ValueError('Provide a safe accessible --store path')
        return header+'FILE_REFERENCE: '+store+'\nRead SKILL.md, COMMON_RULES.md, PROMPT_ROUTER.md and CAPABILITY_ENGINE.md, then selected profile and current project docs. If inaccessible, report NO_ACCESS; request only needed text.\n'
    if kind not in ('inline','api'): raise ValueError('Unknown adapter')
    folder = catalog if catalog is not None else Path(__file__).resolve().parent
    instructions = portable_instructions(folder, result['modes'][0])
    return header+('API_MESSAGE (text only; no request sent)' if kind=='api' else 'INLINE_TEXT')+'\n'+instructions+'\nSupply approved project context and relevant full instructions before actions requiring additional details.\n'


LOCAL_TOOLS = ('git', 'python', 'codex', 'opencode', 'claude', 'gemini', 'ollama')


def probe_local():
    """Report PATH observations without invoking clients or implying authorization."""
    return {
        'schema': 1,
        'version': VERSION,
        'operating_system': platform.system(),
        'python_version': platform.python_version(),
        'cli_on_path': {name: shutil.which(name) is not None for name in LOCAL_TOOLS},
        'permissions': 'NOT_EVALUATED',
        'network': 'UNKNOWN',
        'quota': 'UNKNOWN',
    }


def main(argv=None):
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--profile',type=Path); ap.add_argument('--adapter',choices=['file','inline','api']); ap.add_argument('--store')
    ap.add_argument('--probe-local', action='store_true')
    a=ap.parse_args(argv)
    if a.probe_local:
        if a.profile or a.adapter or a.store:
            ap.error('--probe-local cannot be combined with profile or adapter options')
        print(json.dumps(probe_local(), indent=2))
        return 0
    try:
        profile={}
        if a.profile:
            if not a.profile.is_file() or a.profile.stat().st_size>MAX_BYTES: raise ValueError('Profile unavailable or too large')
            profile=json.loads(a.profile.read_text(encoding='utf-8'))
        result=classify(profile)
        print(adapter_text(a.adapter,result,a.store) if a.adapter else json.dumps(result,ensure_ascii=False,indent=2))
        return 0
    except (ValueError,OSError,UnicodeError) as e:
        print('Invalid input: '+str(e),file=sys.stderr);return 1

if __name__=='__main__': sys.exit(main())
