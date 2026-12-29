import unittest,tempfile
from pathlib import Path
from PIL import Image
from unittest.mock import patch
import utility_ops as o
class NewToolsTests(unittest.TestCase):
 def test_host_validation(self):
  for h in ['127.0.0.1','::1','example.com']:self.assertEqual(o.clean_host(h),h)
  for h in ['-n 99','https://example.com/','a;whoami',"x'bad",'a..b',"fe80::1%a';whoami;'"]:
   with self.assertRaises(ValueError):o.clean_host(h)
 def test_image_preserve_and_unique(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d);source=p/'source.png';Image.new('RGBA',(400,200),(10,20,30,0)).save(source);before=source.read_bytes()
   target,size,_,_=o.convert_image(source,p,'JPEG',100,100,80)
   self.assertEqual(size,(100,50))
   with Image.open(target) as converted:self.assertEqual(converted.getpixel((0,0)),(255,255,255))
   target2,*_=o.convert_image(source,p,'JPEG',100,100,80);self.assertNotEqual(target,target2)
   ico,*_=o.convert_image(source,p,'ICO')
   with Image.open(ico) as converted:self.assertEqual(len(converted.ico.sizes()),7)
   self.assertEqual(source.read_bytes(),before)
 def test_qr_roundtrip_chinese(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d)/'qr.png';text='你好，lzk的大作 https://example.com';o.make_qr(text).save(p);self.assertEqual(o.read_qr(p),text)
   p2=Path(d)/'blank.png';Image.new('RGB',(200,200),'white').save(p2)
   with self.assertRaises(ValueError):o.read_qr(p2)
if __name__=='__main__':unittest.main()
