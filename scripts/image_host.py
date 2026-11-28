#!/usr/bin/env python3
"""Configure a local image host, cache verified uploads, and rewrite final HTML."""
import argparse
import hashlib
from html.parser import HTMLParser
import html
import json
import mimetypes
import os
from pathlib import Path
import re
import secrets
import sys
import urllib.request
from urllib.parse import urlsplit, unquote

class HostError(ValueError): pass

DEFAULT_CONFIG = Path('workspace/config/image-host.json')
DEFAULT_CACHE = Path('workspace/cache/image-host.json')

def digest(data): return hashlib.sha256(data).hexdigest()
def save(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix('.tmp')
    temporary.write_text(json.dumps(data, ensure_ascii=False, indent=2)+'\n')
    temporary.chmod(0o600)
    temporary.replace(path)

def https_url(url):
    p = urlsplit(url)
    if p.scheme != 'https' or not p.hostname or p.username or p.password or re.search(r'(?i)(token|secret|signature|api.?key|auth|expires)=', p.query):
        raise HostError('Expected an anonymous, durable HTTPS URL without credentials')
    return url

class Images(HTMLParser):
    def __init__(self): super().__init__(convert_charrefs=True); self.sources=[]
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if 'srcset' in a or re.search(r'url\s*\(', a.get('style',''), re.I):
            raise HostError('Convert srcset and CSS image references to explicit img before uploading')
        if tag == 'style': raise HostError('Inline styles before uploading')
        if tag in ('img','image'):
            value = a.get('src') if tag == 'img' else a.get('href', a.get('xlink:href'))
            if not value: raise HostError('Image has no explicit source; resolve lazy images first')
            self.sources.append(value)

def sources(text):
    parser=Images(); parser.feed(text); return list(dict.fromkeys(parser.sources))

def verify(url):
    https_url(url)
    with urllib.request.urlopen(url, timeout=30) as response:
        https_url(response.url)
        if not response.headers.get_content_type().startswith('image/'):
            raise HostError('Image URL did not return an image')
        data=response.read(25*1024*1024+1)
        if len(data)>25*1024*1024 or not data: raise HostError('Invalid image size')
    return digest(data)

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        raise HostError('Upload endpoint redirected; confirm the endpoint before retrying')

def upload_one(config, data, mime, key):
    boundary='wechat-'+secrets.token_hex(16)
    ext=mimetypes.guess_extension(mime) or '.bin'
    body=(f'--{boundary}\r\nContent-Disposition: form-data; name="{config["field"]}"; filename="image{ext}"\r\nContent-Type: {mime}\r\n\r\n').encode()+data+f'\r\n--{boundary}--\r\n'.encode()
    request=urllib.request.Request(config['endpoint'],data=body,headers={'Content-Type':'multipart/form-data; boundary='+boundary,'Authorization':config.get('auth_prefix','')+key})
    with urllib.request.build_opener(NoRedirect).open(request,timeout=45) as response:
        result=json.loads(response.read(1024*1024))
    if 'code' in result and result['code'] != 200: raise HostError('Image host did not report upload success; reconcile host history before retrying')
    value=result
    for part in config['url_field'].split('.'): value=value[part]
    return https_url(value)

def run_upload(input_path, config, cache_path, manifest, send=upload_one, check=verify):
    config_hash=digest(json.dumps(config,sort_keys=True).encode())
    cache=json.loads(cache_path.read_text()) if cache_path.exists() else {}
    records=[]
    text=input_path.read_text()
    # Validate the complete input list before any network mutation.
    assets=[]
    for src in sources(text):
        if urlsplit(src).scheme == 'https': assets.append((src,None,None));continue
        if urlsplit(src).scheme or src.startswith(('/', '\\')): raise HostError('Use relative local images or HTTPS images')
        file=(input_path.parent/unquote(src)).resolve()
        mime=mimetypes.guess_type(file.name)[0]
        if mime not in {'image/png','image/jpeg','image/webp','image/gif'}: raise HostError('Upload PNG/JPEG/WebP/GIF; flatten SVG decorations first')
        data=file.read_bytes()
        if not data or len(data)>25*1024*1024: raise HostError('Invalid local image size')
        signatures={'image/png':data.startswith(b'\x89PNG\r\n\x1a\n'), 'image/jpeg':data.startswith(b'\xff\xd8\xff'), 'image/gif':data[:6] in (b'GIF87a',b'GIF89a'), 'image/webp':data[:4]==b'RIFF' and data[8:12]==b'WEBP'}
        if not signatures[mime]:raise HostError('Local image bytes do not match their format')
        assets.append((src,data,mime))
    for src,data,mime in assets:
        if data is None:
            records.append({'asset':src,'sha256':check(src),'url':src});continue
        sha=digest(data); cache_key=config_hash+':'+sha
        entry=cache.get(cache_key)
        if entry and entry.get('status')=='uncertain': raise HostError('An earlier upload has uncertain status; reconcile host history and cache before retrying')
        if entry:
            url=entry['url']
        else:
            key=os.environ.get(config['key_env'],'')
            if not key or any(c in key for c in '\r\n'): raise HostError('Configure the image-host credential environment variable locally')
            cache[cache_key]={'status':'uncertain','sha256':sha};save(cache_path,cache)
            url=send(config,data,mime,key)
            cache[cache_key]={'status':'uploaded','url':url,'sha256':sha};save(cache_path,cache)
        if check(url)!=sha: raise HostError('Hosted image differs from the original; preserve original bytes or choose another host')
        cache[cache_key]={'status':'verified','url':url,'sha256':sha};save(cache_path,cache)
        records.append({'asset':src,'sha256':sha,'url':url})
        save(manifest,{'version':1,'input_sha256':digest(text.encode()),'complete':False,'images':records})
    save(manifest,{'version':1,'input_sha256':digest(text.encode()),'complete':True,'images':records})

def apply(input_path, manifest, output):
    text=input_path.read_text(); data=json.loads(manifest.read_text())
    if not data.get('complete') or data['input_sha256']!=digest(text.encode()): raise HostError('Manifest is incomplete or belongs to another source version')
    records={r['asset']:r for r in data['images']}
    for src in sources(text):
        if src not in records: raise HostError('Manifest is missing an image')
        record=records[src];https_url(record['url'])
        if not src.startswith('https://') and digest((input_path.parent/unquote(src)).read_bytes())!=record['sha256']:
            raise HostError('Local image changed after upload')
    def replace(match):
        attr,quote,value=match.groups();record=records.get(html.unescape(value))
        return f'{attr}={quote}{html.escape(record["url"],quote=True)}{quote}' if record else match[0]
    text=re.sub(r'''\b(src|href|xlink:href)\s*=\s*(["'])(.*?)\2''',replace,text)
    if any(not s.startswith('https://') for s in sources(text)): raise HostError('Unquoted or unresolved image source; normalize HTML first')
    output.parent.mkdir(parents=True,exist_ok=True)
    with output.open('x') as f:f.write(text)

def main():
    p=argparse.ArgumentParser(description=__doc__);sub=p.add_subparsers(dest='command',required=True)
    init=sub.add_parser('configure');init.add_argument('--config',type=Path,default=DEFAULT_CONFIG);init.add_argument('--endpoint',default='https://s.ee/api/v1/file/upload');init.add_argument('--key-env',default='WECHAT_IMAGE_API_KEY');init.add_argument('--field',default='smfile');init.add_argument('--url-field',default='data.url');init.add_argument('--auth-prefix',default='')
    up=sub.add_parser('upload');up.add_argument('input',type=Path);up.add_argument('--manifest',type=Path,required=True);up.add_argument('--config',type=Path,default=DEFAULT_CONFIG);up.add_argument('--cache',type=Path,default=DEFAULT_CACHE)
    ap=sub.add_parser('apply');ap.add_argument('input',type=Path);ap.add_argument('--manifest',type=Path,required=True);ap.add_argument('--out',type=Path,required=True)
    a=p.parse_args()
    try:
        if a.command=='configure':
            if a.config.exists():raise HostError('Configuration already exists; edit the local profile to change hosts')
            https_url(a.endpoint)
            if not re.fullmatch(r'[A-Z_][A-Z0-9_]*',a.key_env) or not re.fullmatch(r'[A-Za-z0-9_]+',a.field):raise HostError('Invalid credential variable or multipart field')
            save(a.config,{'version':1,'endpoint':a.endpoint,'key_env':a.key_env,'field':a.field,'url_field':a.url_field,'auth_prefix':a.auth_prefix})
        elif a.command=='upload':
            if not a.config.exists():raise HostError('Configure an image host first: wechat.py images configure; set its credential locally')
            config=json.loads(a.config.read_text());https_url(config['endpoint'])
            if not re.fullmatch(r'[A-Za-z0-9_]+',config['field']):raise HostError('Invalid multipart field')
            run_upload(a.input,config,a.cache,a.manifest)
        else:apply(a.input,a.manifest,a.out)
        print('Image-host operation completed.')
    except Exception as e:
        p.exit(1, (str(e) if isinstance(e,HostError) else 'Image operation failed; inspect local inputs or host status. No response or credential was logged.')+'\n')
if __name__=='__main__':main()
