#!/usr/bin/env python3
"""Build a source ZIP from committed Git files, including pinned submodules."""
import argparse
import io
from pathlib import Path
import subprocess
import zipfile
from release_audit import ROOT, audit


def add_repository(archive, repo, prefix):
    data=subprocess.check_output(['git','-C',str(repo),'archive','--format=zip','HEAD'])
    with zipfile.ZipFile(io.BytesIO(data)) as source:
        for entry in source.infolist():
            if not entry.is_dir():archive.writestr(prefix+entry.filename,source.read(entry))
    tree=subprocess.check_output(['git','-C',str(repo),'ls-tree','-rz','HEAD']).split(b'\0')
    for entry in tree:
        if not entry:continue
        meta,name=entry.split(b'\t',1);mode,kind,oid=meta.split()
        if mode!=b'160000':continue
        sub=repo/name.decode()
        if not (sub/'.git').exists():raise SystemExit('Initialize submodules before packaging')
        actual=subprocess.check_output(['git','-C',str(sub),'rev-parse','HEAD']).strip()
        if actual!=oid:raise SystemExit('Submodule commit differs from recorded Git link')
        if subprocess.check_output(['git','-C',str(sub),'status','--porcelain']).strip():raise SystemExit('Commit submodule changes before packaging')
        add_repository(archive,sub,prefix+name.decode()+'/')


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--out',type=Path,required=True);args=p.parse_args()
    if subprocess.check_output(['git','-C',str(ROOT),'status','--porcelain']).strip():raise SystemExit('Commit reviewed changes before packaging')
    if not audit()['passed']:raise SystemExit('Release audit failed; run release_audit.py')
    out=args.out.resolve()
    if not out.is_relative_to(ROOT/'output'):raise SystemExit('Write release archives into output/')
    out.parent.mkdir(parents=True,exist_ok=True)
    temporary=out.with_suffix('.tmp')
    try:
        with zipfile.ZipFile(temporary,'w',compression=zipfile.ZIP_DEFLATED) as archive:add_repository(archive,ROOT,'wechat-mp-layout/')
        temporary.replace(out)
    finally:temporary.unlink(missing_ok=True)
    print(str(out.relative_to(ROOT)))

if __name__=='__main__':main()
