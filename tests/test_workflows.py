import json
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import image_host as host
from read_clipboard import fragment
import contribute

class WorkflowTests(unittest.TestCase):
    def test_windows_clipboard_offsets_are_bytes_not_characters(self):
        body='<p>中文与 HTML</p>'.encode()
        header=b'Version:1.0\r\nStartFragment:0000000000\r\nEndFragment:0000000000\r\n'
        start=len(header)
        header=header.replace(b'StartFragment:0000000000',f'StartFragment:{start:010d}'.encode()).replace(b'EndFragment:0000000000',f'EndFragment:{start+len(body):010d}'.encode())
        self.assertEqual(fragment(header+body),body.decode())
        with self.assertRaises(ValueError):fragment(b'just text')
        with self.assertRaises(ValueError):fragment(b'Version:1.0\nStartFragment:50\nEndFragment:90')

    def test_upload_cache_apply_and_changed_source(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);data=b'\x89PNG\r\n\x1a\nexample';(root/'image.png').write_bytes(data)
            article=root/'article.html';article.write_text('<section><img src="image.png"></section>')
            config={'endpoint':'https://images.example/upload','field':'file','url_field':'data.url','key_env':'TEST_IMAGE_KEY'}
            count=[]
            def send(*args):count.append(True);return 'https://images.example/image.png'
            check=lambda url:host.digest(data)
            with patch.dict(os.environ,{'TEST_IMAGE_KEY':'example-key'}):
                host.run_upload(article,config,root/'cache.json',root/'manifest.json',send,check)
            # Reuse works without the credential, but still verifies anonymous bytes.
            with patch.dict(os.environ,{},clear=True):
                host.run_upload(article,config,root/'cache.json',root/'manifest.json',send,check)
            self.assertEqual(len(count),1)
            host.apply(article,root/'manifest.json',root/'hosted.html')
            self.assertIn('https://images.example/image.png',(root/'hosted.html').read_text())
            self.assertNotIn('example-key',(root/'cache.json').read_text())
            (root/'image.png').write_bytes(data+b'changed')
            with self.assertRaisesRegex(ValueError,'changed'):host.apply(article,root/'manifest.json',root/'stale.html')

    def test_uncertain_upload_stops_retry_and_unsupported_images_fail_before_send(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);(root/'a.png').write_bytes(b'\x89PNG\r\n\x1a\nexample')
            article=root/'a.html';article.write_text('<img src="a.png">')
            config={'endpoint':'https://images.example/upload','field':'file','url_field':'data.url','key_env':'TEST_IMAGE_KEY'}
            def fail(*args):raise TimeoutError()
            with patch.dict(os.environ,{'TEST_IMAGE_KEY':'example-key'}):
                with self.assertRaises(TimeoutError):host.run_upload(article,config,root/'cache.json',root/'manifest.json',fail)
                with self.assertRaisesRegex(ValueError,'uncertain'):host.run_upload(article,config,root/'cache.json',root/'manifest.json',fail)
            with self.assertRaises(ValueError):host.sources('<img src="a.png" srcset="b.png 2x">')
            with self.assertRaises(ValueError):host.https_url('https://example.com/a?token=private')

    def test_upload_adapter_extracts_only_public_url(self):
        class Reply:
            def __enter__(self):return self
            def __exit__(self,*args):pass
            def read(self,*args):return json.dumps({'code':200,'data':{'url':'https://images.example/a.png','delete':'private-delete'}}).encode()
        class Opener:
            def open(self,request,timeout):
                self.request=request
                return Reply()
        opener=Opener()
        with patch('image_host.urllib.request.build_opener',return_value=opener):
            url=host.upload_one({'endpoint':'https://images.example/upload','field':'file','url_field':'data.url'},b'image bytes','image/png','example-key')
        self.assertEqual(url,'https://images.example/a.png')
        self.assertEqual(opener.request.get_header('Authorization'),'example-key')
        self.assertNotIn(b'example-key',opener.request.data)
        self.assertIn(b'name="file"',opener.request.data)

    def test_contribution_requires_real_evidence_and_rejects_paths(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            manifest={'version':1,'id':'sample','name':'Example','kind':'style','summary':'Reading rhythm','tags':['reading'],'slots':['title','body'],'invariants':['left alignment'],'adaptation':['long title wraps'],'provenance':{'method':'original','sources':[],'license':'AGPL-3.0-or-later','rights_note':'Original generic example'}}
            contribute.write(root/'manifest.json',manifest)
            (root/'source.html').write_text('<section><h1 style="font-size:24px">标题</h1><p>正文内容。</p></section>')
            (root/'stress.html').write_text('<section><h1 style="font-size:24px">用更长的标题验证换行与自然高度</h1><p>更多正文内容，用于确认同一构图可以适配篇幅的变化。</p></section>')
            contribute.build(root)
            with self.assertRaisesRegex(ValueError,'Review content'):contribute.check(root,True)
            review=contribute.read(root/'review.json');review['reviewer']='test fixture'
            for group in contribute.GROUPS:review['checks'][group]={'status':'passed','observations':['Synthetic test acknowledgment; not a published design review.']}
            contribute.write(root/'review.json',review)
            self.assertEqual(contribute.check(root,True)['id'],'sample')
            (root/'reference-private.html').write_text('private source must not be registered')
            dest=contribute.register(root,root/'library')
            self.assertFalse((dest/'reference-private.html').exists())
            with self.assertRaisesRegex(ValueError,'already registered'):contribute.register(root,root/'library')
            (root/'source.html').write_text('<p>changed</p>')
            with self.assertRaisesRegex(ValueError,'stale'):contribute.check(root,True)
            (root/'assets').mkdir()
            (root/'assets'/'metadata.jpg').write_bytes(b'\xff\xd8\xffExif\x00\x00private metadata')
            with self.assertRaisesRegex(ValueError,'metadata'):contribute.check(root)
            (root/'assets'/'metadata.jpg').unlink()
            manifest['id']='../escape';contribute.write(root/'manifest.json',manifest)
            with self.assertRaises(ValueError):contribute.check(root)

if __name__=='__main__':unittest.main()
