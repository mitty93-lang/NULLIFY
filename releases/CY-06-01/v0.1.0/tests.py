import base64,json,sys,subprocess,unittest
from pathlib import Path
from attachmentshelf import inventory
D=Path('example.eml').read_bytes()
class T(unittest.TestCase):
 def first(self,b=D):return inventory(b)['attachments'][0]
 def test_dual_signal(self):self.assertEqual(self.first()['review'],['executable_filename','executable_header'])
 def test_privacy(self):self.assertNotIn('fixture.exe',json.dumps(inventory(D)))
 def test_sizes(self):self.assertEqual((self.first()['size'],inventory(D)['decoded_bytes']),(5,5))
 def test_header_only(self):self.assertEqual(self.first(D.replace(b'fixture.exe',b'fixture.txt'))['review'],['executable_header'])
 def test_mismatch(self):self.assertIn('pdf_type_header_mismatch',self.first(D.replace(b'application/octet-stream',b'application/pdf'))['review'])
 def test_container(self):self.assertEqual(self.first(D.replace(b'TVouLi4=',base64.b64encode(bytes([80,75,3,4]))))['classification'],'archive_header')
 def test_unsupported_enc(self):
  with self.assertRaises(ValueError):inventory(D.replace(b'base64',b'unsupported'))
 def test_malformed(self):
  with self.assertRaises(ValueError):inventory(D.replace(b'TVouLi4=',b'!'))
 def test_embedded_message_is_not_traversed(self):
  b=b'From: demo@example.invalid\r\nContent-Type: message/rfc822\r\n\r\n'+D
  self.assertEqual([x['classification'] for x in inventory(b)['attachments']],['embedded_message'])
 def test_cli(self):self.assertEqual(json.loads(subprocess.check_output([sys.executable,'attachmentshelf.py','example.eml'])),inventory(D))
if __name__=='__main__':unittest.main()
