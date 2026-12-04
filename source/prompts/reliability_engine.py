#!/usr/bin/env python3
"""Offline contract checks. Not an authentication provider, scheduler or authority.
Trusted inputs must come from a protected caller, not the agent/report under review.
All checks are non-executing; even successful checks do not authorize operations.
"""
import hashlib
import json
import re
import stat
import os
import xml.etree.ElementTree as ET
from pathlib import Path, PurePosixPath

VERSION = '4.2.1'
MAX_BYTES = 4 * 1024 * 1024
SHA = re.compile(r'[0-9a-f]{64}\Z')
ID = re.compile(r'[A-Za-z0-9_.:/-]{1,128}\Z')

class CheckError(ValueError): pass

def require(condition, message):
    if not condition: raise CheckError(message)

def keys(obj, expected):
    require(type(obj) is dict and set(obj) == set(expected), 'Unexpected schema fields')

def identifier(v):
    require(isinstance(v,str) and ID.fullmatch(v), 'Invalid identifier')
    return v

def hash_value(v):
    require(isinstance(v,str) and SHA.fullmatch(v), 'Invalid SHA-256')
    return v

def sha(raw): return hashlib.sha256(raw).hexdigest()

def strict_json(raw):
    require(isinstance(raw,(str,bytes)) and len(raw)<=MAX_BYTES,'Invalid JSON size')
    def pairs(rows):
        out={}
        for k,v in rows:
            require(k not in out, 'Duplicate JSON key'); out[k]=v
        return out
    return json.loads(raw,object_pairs_hook=pairs,parse_constant=lambda _: (_ for _ in ()).throw(CheckError('Nonfinite JSON')))

def canonical(obj):
    return json.dumps(obj,sort_keys=True,ensure_ascii=False,separators=(',',':'),allow_nan=False).encode('utf-8')

def bounded_int(v, minimum=0, maximum=10**12):
    require(type(v) is int and minimum<=v<=maximum,'Invalid numeric limit'); return v

def relative_path(value):
    require(isinstance(value,str) and 0<len(value)<=1024,'Invalid relative path')
    p=PurePosixPath(value)
    require(not p.is_absolute() and p.as_posix()==value and value!='.' and not any(x in ('.','..') for x in p.parts),'Unsafe path')
    for x in p.parts:
        require(not any(ord(c)<32 or c in '\\:<>|?*"' for c in x) and not x.endswith((' ','.')) and not re.fullmatch(r'(?i)(CON|PRN|AUX|NUL|COM[1-9¹²³]|LPT[1-9¹²³])(?:\..*)?',x),'Unsafe Windows path')
    return p

def read_artifact(root, name):
    """Static link/hardlink checks plus descriptor identity. Requires isolated root;
    not race-proof against an adversary able to rename ancestors."""
    root=Path(os.path.abspath(root)); p=root.joinpath(*relative_path(name).parts)
    for q in (*reversed(p.parents),p):
        s=q.lstat()
        require(not stat.S_ISLNK(s.st_mode) and not getattr(s,'st_file_attributes',0)&0x400,'Link/reparse refused')
    s=p.lstat(); require(stat.S_ISREG(s.st_mode) and s.st_nlink==1 and s.st_size<=MAX_BYTES,'Unsafe artifact')
    fd=os.open(p,os.O_RDONLY|getattr(os,'O_BINARY',0)|getattr(os,'O_NOFOLLOW',0)|getattr(os,'O_NONBLOCK',0))
    with os.fdopen(fd,'rb') as f:
        t=os.fstat(f.fileno()); require(stat.S_ISREG(t.st_mode) and t.st_nlink==1 and (t.st_dev,t.st_ino)==(s.st_dev,s.st_ino),'Artifact changed')
        raw=f.read(MAX_BYTES+1); require(len(raw)<=MAX_BYTES,'Artifact too large')
        end=os.fstat(f.fileno()); require((end.st_size,end.st_mtime_ns,end.st_ctime_ns)==(t.st_size,t.st_mtime_ns,t.st_ctime_ns),'Artifact changed during read')
    return raw

def action_digest(action):
    keys(action,('project_id','task_id','revision','scope_ref','operation','target','parameters_sha256'))
    for k in ('project_id','task_id','scope_ref','operation'): identifier(action[k])
    bounded_int(action['revision'],1,1000000); relative_path(action['target']); hash_value(action['parameters_sha256'])
    return sha(canonical(action))

def owner_binding(action, *, trusted_receipt=None, now_epoch=None):
    """Validate binding only. Receipt must be authenticated OUTSIDE this module.
    Missing receipt => BLOCKED; successful binding never grants permission.
    The protected runtime atomically consumes nonce, verifies user presence,
    authenticates provider, scope and display, and prevents replay separately.
    """
    digest=action_digest(action)
    if trusted_receipt is None: return {'status':'BLOCKED','reason':'NO_AUTHENTICATED_OWNER_RECEIPT','execution_authorized':False}
    keys(trusted_receipt,('action_sha256','nonce','expires_epoch','decision'))
    identifier(trusted_receipt['nonce']); hash_value(trusted_receipt['action_sha256']); bounded_int(trusted_receipt['expires_epoch'])
    bounded_int(now_epoch)
    ok=trusted_receipt['action_sha256']==digest and trusted_receipt['decision']=='APPROVED' and now_epoch<trusted_receipt['expires_epoch']
    return {'status':'BINDING_MATCH_NOT_AUTHORIZATION' if ok else 'BLOCKED','execution_authorized':False,'action_sha256':digest}

def recovery_check(previous, *, read_only):
    require(type(read_only) is bool,'Invalid operation class')
    require(previous in ('NOT_STARTED','NO_SEND_VERIFIED','TERMINAL_RECONCILED','CLAIMED','IN_PROGRESS','SENT_NOT_VERIFIED','OUTCOME_UNKNOWN','UNKNOWN'),'Unknown prior state')
    # A terminal previous attempt never grants retry; a fresh approved revision is required.
    if previous in ('CLAIMED','IN_PROGRESS','SENT_NOT_VERIFIED','OUTCOME_UNKNOWN','UNKNOWN'):
        return {'status':'BLOCKED','reason':'RECONCILIATION_REQUIRED','execution_authorized':False}
    return {'status':'ELIGIBLE_FOR_RUNTIME_REVIEW','requires_new_revision':previous=='TERMINAL_RECONCILED','execution_authorized':False}

def budget_check(estimate, *, trusted_allowance=None, now_epoch=None):
    """Integer units; caller verifies provider/account, currency, quota and reservation."""
    keys(estimate,('provider','account_ref','additional_microunits','tokens','requests'))
    for k in ('provider','account_ref'): identifier(estimate[k])
    for k in ('additional_microunits','tokens','requests'): bounded_int(estimate[k])
    if trusted_allowance is None: return {'status':'BLOCKED','reason':'ALLOWANCE_UNKNOWN','execution_authorized':False}
    keys(trusted_allowance,('provider','account_ref','additional_microunits','tokens','requests','expires_epoch','extra_usage_off'))
    for k in ('provider','account_ref'): identifier(trusted_allowance[k])
    for k in ('additional_microunits','tokens','requests','expires_epoch'): bounded_int(trusted_allowance[k])
    bounded_int(now_epoch); require(type(trusted_allowance['extra_usage_off']) is bool,'Invalid extra usage state')
    ok=(all(estimate[k]==trusted_allowance[k] for k in ('provider','account_ref')) and now_epoch<trusted_allowance['expires_epoch'] and trusted_allowance['extra_usage_off'] and all(estimate[k]<=trusted_allowance[k] for k in ('additional_microunits','tokens','requests')))
    return {'status':'LIMITS_MATCH_NOT_RESERVATION' if ok else 'BLOCKED','execution_authorized':False}

def memory_record(text, source_ref):
    require(isinstance(text,str) and 0<len(text)<=20000,'Invalid memory text');identifier(source_ref)
    return {'schema':1,'kind':'PROPOSAL','source_ref':source_ref,'text':text,'content_sha256':sha(text.encode('utf-8')),'authority':False}

def junit_cases(raw):
    require(len(raw)<=MAX_BYTES and not re.search(br'<!\s*(?:DOCTYPE|ENTITY)',raw,re.I),'Unsafe XML')
    # Reject alternate encodings; a report is data, never executable.
    require(b'\x00' not in raw,'Non-UTF8 XML'); raw.decode('utf-8')
    root=ET.fromstring(raw); require(root.tag in ('testsuite','testsuites'),'Invalid JUnit root')
    result={}
    for tc in root.iter('testcase'):
        key=(tc.get('classname',''),tc.get('name',''))
        require(all(isinstance(v,str) and 0<len(v)<=256 for v in key) and key not in result,'Missing or duplicate testcase')
        result[key]='FAILED' if tc.find('failure') is not None or tc.find('error') is not None else 'NOT_RUN' if tc.find('skipped') is not None else 'PASS'
    require(bool(result),'Empty JUnit report')
    return result

def evidence_check(root, *, trusted_expected, report_path, report_sha256, requirement_tests):
    """Verify exact artifact bytes and expected JUnit cases, not origin/authenticity.
    trusted_expected is an independently obtained snapshot manifest, including report.
    requirement_tests must be an accepted RTM, not authored by the executor alone.
    """
    require(type(trusted_expected) is dict and 0<len(trusted_expected)<=4096,'Invalid expected manifest')
    require(len({n.casefold() for n in trusted_expected})==len(trusted_expected),'Case collision')
    hash_value(report_sha256); require(trusted_expected.get(report_path)==report_sha256,'Report not pinned')
    for name,digest in trusted_expected.items():
        require(sha(read_artifact(root,name))==hash_value(digest),'Artifact hash mismatch: '+name)
    raw=read_artifact(root,report_path); require(sha(raw)==report_sha256,'Report changed')
    cases=junit_cases(raw); require(type(requirement_tests) is dict and bool(requirement_tests),'Missing RTM')
    rows={}
    for rid, tests in requirement_tests.items():
        identifier(rid);require(type(tests) is list and bool(tests),'Missing requirement tests')
        require(all(type(t) in (list,tuple) and len(t)==2 and all(isinstance(v,str) and v for v in t) for t in tests),'Invalid RTM test ID')
        states=[cases.get(tuple(t),'NOT_RUN') for t in tests]
        rows[rid]='FAILED' if 'FAILED' in states else 'NOT_RUN' if 'NOT_RUN' in states else 'PASS'
    ok=all(v=='PASS' for v in rows.values()) and all(v=='PASS' for v in cases.values())
    return {'status':'EVIDENCE_CONSISTENT_NOT_INDEPENDENTLY_VERIFIED' if ok else 'BLOCKED','requirements':rows,'tests':len(cases),'execution_authorized':False,'independent_verification':'NOT_ESTABLISHED'}

def migration_check(before_root, after_root, restored_root, *, invariants):
    """Check byte-identical invariant exports from isolated migration/restore rehearsals.
    Does not run migrations, inspect production, or prove database-level semantics."""
    require(type(invariants) is dict and bool(invariants),'No approved invariants')
    require(len({Path(p).resolve() for p in (before_root,after_root,restored_root)})==3,'Separate rehearsal roots required')
    for name,expected in invariants.items():
        hash_value(expected)
        for root in (before_root,after_root,restored_root):
            require(sha(read_artifact(root,name))==expected,'Invariant mismatch: '+name)
    return {'status':'REHEARSAL_INVARIANTS_MATCH','production_authorized':False,'execution_authorized':False}
