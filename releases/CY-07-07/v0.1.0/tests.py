import json,sys,subprocess,unittest,tempfile
from pathlib import Path
from textharbor import convert
D=json.loads(Path('example.json').read_text())['html'].encode()
class T(unittest.TestCase):
 def test_extract(self):self.assertEqual(convert(D,100)['plain_text'],'Bulletin\nRead this update.')
 def test_no_attributes(self):self.assertNotIn('redacted.example',json.dumps(convert(D,100)))
 def test_counts(self):self.assertEqual(convert(D,100)['removed_containers'],{'comment':1,'img':1,'script':1})
 def test_nested(self):self.assertEqual(convert(b'<template><svg>not seen</svg>still hidden</template>shown',100)['plain_text'],'shown')
 def test_malformed(self):self.assertTrue(convert(b'<template><script>not seen</template>',100)['ended_inside_suppressed_container'])
 def test_scripts_self_closed(self):self.assertEqual(convert(b'<script/>ignored',100)['plain_text'],'')
 def test_entities(self):self.assertEqual(convert(b'&lt;literal&gt; &amp; &#x202E;A',100)['plain_text'],'<literal> & A')
 def test_limit(self):self.assertEqual((convert(b'abcdef',3)['plain_text'],convert(b'abcdef',3)['truncated']),('abc',True))
 def test_bad_utf8(self):
  with self.assertRaises(ValueError):convert(bytes([255]),100)
 def test_cli(self):
  with tempfile.TemporaryDirectory() as d:
   f=Path(d)/'sample.html';f.write_bytes(Path('example.html').read_bytes())
   self.assertEqual(json.loads(subprocess.check_output([sys.executable,'textharbor.py',str(f)])),convert(Path('example.html').read_bytes(),12000))
if __name__=='__main__':unittest.main()
