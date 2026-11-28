#!/usr/bin/env python3
"""Audit distributable files and optionally every Git object; print locations only."""
import argparse
import json
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
PRIVATE = {'workspace', 'local', '.local', 'work', 'output', 'node_modules', '.git', 'dist', '.vercel'}
PATTERNS = {
    'private-key': rb'-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----',
    'provider-token': rb'(?:gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{40,}|AKIA[0-9A-Z]{16}|sk-[A-Za-z0-9_-]{32,})',
    'credential-value': rb'''(?i)(?:api[_-]?key|access[_-]?token|client[_-]?secret|password)["'\s]*[:=][\s"']+[A-Za-z0-9_./+\-=]{24,}''',
    'personal-absolute-path': rb'(?:/(?:Users|home)/[A-Za-z0-9_.-]+/|[A-Za-z]:\\Users\\[^\\]+\\|/var/folders/[A-Za-z0-9_/.-]+)',
    'credential-url': rb'https?://[^\s/<>]+:[^\s/<>]+@',
}

def git(*args, input=None):
    return subprocess.check_output(['git', '-C', str(ROOT), *args], input=input)

def scan(label, data):
    return [{'location':label, 'rule':name} for name,pat in PATTERNS.items() if re.search(pat,data)]

def audit(history=False):
    findings=[]
    files=git('ls-files','--cached','--others','--exclude-standard','-z').decode().split('\0')[:-1]
    count=0
    for name in sorted(set(files)):
        p=ROOT/name
        if not p.exists():continue
        if p.is_dir():
            status = subprocess.check_output(['git','-C',str(p),'status','--porcelain']).strip()
            if status:findings.append({'location':name,'rule':'modified-submodule'})
            subfiles=subprocess.check_output(['git','-C',str(p),'ls-files','-z']).decode().split('\0')[:-1]
            for subfile in subfiles:
                target=p/subfile
                if target.is_file():findings.extend(scan(name+'/'+subfile,target.read_bytes()))
            continue
        count+=1
        if Path(name).parts[0] in PRIVATE or p.is_symlink():findings.append({'location':name,'rule':'private-or-symlink'});continue
        if p.suffix.lower() in {'.pem','.key','.p12','.pfx','.docx','.pdf','.zip'} or p.name.startswith('.env'):
            findings.append({'location':name,'rule':'unexpected-release-file'})
        findings.extend(scan(name,p.read_bytes()))
    # New community entries must remain reviewed and match their stable directory IDs.
    from contribute import check as check_contribution
    for manifest in sorted((ROOT/'assets/contributions').glob('*/manifest.json')):
        try:
            entry=check_contribution(manifest.parent,True)
            if entry['id']!=manifest.parent.name:raise ValueError('ID mismatch')
        except Exception:
            findings.append({'location':str(manifest.relative_to(ROOT)),'rule':'invalid-contribution'})
    obj_count=0
    if history:
        objects=git('cat-file','--batch-all-objects','--batch-check=%(objectname) %(objecttype)').decode().splitlines()
        proc=subprocess.Popen(['git','-C',str(ROOT),'cat-file','--batch'],stdin=subprocess.PIPE,stdout=subprocess.PIPE)
        for line in objects:
            oid,kind=line.split()
            if kind not in {'blob','commit','tag','tree'}:continue
            proc.stdin.write((oid+'\n').encode());proc.stdin.flush()
            header=proc.stdout.readline().split();size=int(header[2]);data=proc.stdout.read(size);proc.stdout.read(1)
            obj_count+=1;findings.extend(scan('git-object:'+oid,data))
        proc.stdin.close();proc.stdout.close();proc.wait()
        for p in (ROOT/'.git').rglob('*'):
            if p.is_file() and 'objects' not in p.parts and p.name not in {'index'}:
                findings.extend(scan('git-metadata:'+str(p.relative_to(ROOT/'.git')),p.read_bytes()))
    return {'files_scanned':count,'git_objects_scanned':obj_count,'findings':findings,'passed':not findings}

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--history',action='store_true');args=parser.parse_args()
    report=audit(args.history);print(json.dumps(report,indent=2));sys.exit(0 if report['passed'] else 1)
