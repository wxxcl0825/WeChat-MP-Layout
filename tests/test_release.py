import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from release_audit import scan

class ReleaseTests(unittest.TestCase):
    def test_secret_and_personal_path_detection_never_returns_values(self):
        token = b'ghp_' + b'a' * 40
        findings = scan('fixture', token)
        self.assertEqual(findings, [{'location':'fixture', 'rule':'provider-token'}])
        personal = b'/' + b'Users' + b'/example/private.json'
        self.assertTrue(scan('fixture', personal))
        self.assertFalse(scan('fixture', b'workspace/articles/example/source/article.html'))

if __name__ == '__main__':unittest.main()
