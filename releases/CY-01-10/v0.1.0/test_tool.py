# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
# Project creator: Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
# Development assistance: ChatGPT.
import unittest,tempfile,pathlib,subprocess,sys,json
import vmreview as m
class T(unittest.TestCase):
 def runxml(self,s):return m.assess(s.encode())
 def test_local(self):self.assertEqual(self.runxml('<domain><devices><graphics type="vnc" listen="127.0.0.1"/></devices></domain>')['status'],'NO_POLICY_FINDINGS')
 def test_remote(self):self.assertEqual(self.runxml('<domain><devices><graphics type="vnc"><listen type="address" address="0.0.0.0"/></graphics></devices></domain>')['findings'][0]['code'],'GRAPHICS_BIND')
 def test_socket(self):self.assertEqual(self.runxml('<domain><devices><graphics type="spice"><listen type="socket"/></graphics></devices></domain>')['status'],'NO_POLICY_FINDINGS')
 def test_missing(self):self.assertEqual(self.runxml('<domain/>')['status'],'INCOMPLETE')
 def test_unknown(self):self.assertEqual(self.runxml('<domain><devices><graphics type="vnc"/></devices></domain>')['status'],'INCOMPLETE')
 def test_share(self):self.assertEqual(self.runxml('<domain><devices><filesystem/></devices></domain>')['findings'][0]['code'],'WRITABLE_SHARE')
 def test_readonly(self):self.assertEqual(self.runxml('<domain><devices><filesystem><readonly/></filesystem></devices></domain>')['status'],'NO_POLICY_FINDINGS')
 def test_device(self):self.assertEqual(self.runxml('<domain><devices><hostdev/></devices></domain>')['findings'][0]['code'],'DEVICE_PASSTHROUGH')
 def test_label(self):self.assertEqual(self.runxml('<domain><seclabel type="none"/><devices/></domain>')['findings'][0]['code'],'NO_SECURITY_LABEL')
 def test_bridge(self):self.assertEqual(self.runxml('<domain><devices><interface type="bridge"/></devices></domain>')['findings'][0]['code'],'DIRECT_NETWORK')
 def test_dtd(self):
  with self.assertRaises(ValueError):self.runxml('<!DOCTYPE domain><domain/>')
 def test_cli(self):
  with tempfile.TemporaryDirectory() as d:
   p=pathlib.Path(d)/'domain.xml';p.write_text('<domain><devices><graphics type="vnc" listen="0.0.0.0"/></devices></domain>');r=subprocess.run([sys.executable,m.__file__,str(p)],capture_output=True,text=True);self.assertEqual(r.returncode,1);self.assertIn('Adam Joseph Rivers',r.stderr);self.assertEqual(json.loads(r.stdout)['status'],'REVIEW')
 def test_bad_xml(self):
  with self.assertRaises(m.ET.ParseError):self.runxml('<domain>')
