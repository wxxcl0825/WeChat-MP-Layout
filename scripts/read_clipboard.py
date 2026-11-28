#!/usr/bin/env python3
"""Save actual HTML clipboard data without substituting plain text or RTF."""
import argparse
from pathlib import Path
import re
import shutil
import subprocess
import sys


class ClipboardError(ValueError): pass

def fragment(data):
    if data.startswith(b'Version:'):
        offsets = {k.decode(): int(v) for k,v in re.findall(rb'(StartFragment|EndFragment):(\d+)', data)}
        start, end = offsets.get('StartFragment', -1), offsets.get('EndFragment', -1)
        if 0 <= start < end <= len(data):
            data = data[start:end]
        else:
            raise ClipboardError('Invalid Windows HTML clipboard offsets')
    text = data.decode('utf-8-sig').rstrip('\0')
    if not re.search(r'<[a-zA-Z][\s>\w-]', text):
        raise ClipboardError('Clipboard has no HTML; copy the rendered article body or save HTML from the browser')
    return text


def read_html():
    if sys.platform == 'darwin':
        command = ['swift', '-e', 'import AppKit; import Foundation; guard let s = NSPasteboard.general.string(forType: .html) else { exit(2) }; FileHandle.standardOutput.write(Data(s.utf8))']
    elif sys.platform == 'win32':
        command = ['powershell', '-NoProfile', '-STA', '-Command', 'Add-Type -AssemblyName System.Windows.Forms; $v=[Windows.Forms.Clipboard]::GetData("HTML Format"); if (!$v) {exit 2}; [Console]::OutputEncoding=[Text.UTF8Encoding]::new(); [Console]::Write($v)']
    elif shutil.which('wl-paste'):
        command = ['wl-paste', '--type', 'text/html', '--no-newline']
    elif shutil.which('xclip'):
        command = ['xclip', '-selection', 'clipboard', '-t', 'text/html', '-o']
    else:
        raise ClipboardError('Install wl-clipboard/xclip, or use a browser-saved HTML file with study')
    result = subprocess.run(command, capture_output=True, timeout=30)
    if result.returncode:
        raise ClipboardError('HTML clipboard unavailable; use browser-saved HTML with study')
    return fragment(result.stdout)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    try:
        content = read_html()
        args.out.parent.mkdir(parents=True, exist_ok=True)
        with args.out.open('x', encoding='utf-8') as f: f.write(content)
        print('Saved HTML clipboard snapshot; analyze with wechat.py study.')
    except (ValueError, OSError, subprocess.SubprocessError) as e:
        parser.exit(1, str(e) if isinstance(e, ClipboardError) else 'Clipboard capture failed; output was not overwritten.\n')

if __name__ == '__main__': main()
