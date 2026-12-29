import struct
import tempfile
import unittest
import zlib
from pathlib import Path
from PIL import Image
from utility_ops import convert_image


class ImagePrecisionTests(unittest.TestCase):
    def test_gray16_png_keeps_every_sample_and_source(self):
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder);source=root/'gray.png'
            values=[0,100,1000,32000,65535]
            Image.frombytes('I;16',(5,1),struct.pack('<5H',*values)).save(source)
            original=source.read_bytes()
            target,*_=convert_image(source,root,'PNG')
            with Image.open(target) as image:
                self.assertEqual(image.mode,'I;16')
                self.assertEqual([image.getpixel((x,0)) for x in range(5)],values)
            self.assertEqual(source.read_bytes(),original)

    def test_gray16_resize_retains_bit_depth(self):
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder);source=root/'gray.png'
            Image.frombytes('I;16',(4,1),struct.pack('<4H',0,10000,40000,65535)).save(source)
            target,size,*_=convert_image(source,root,'PNG',2,1)
            self.assertEqual(size,(2,1))
            with Image.open(target) as image:
                self.assertEqual(image.mode,'I;16')
                self.assertGreater(image.getpixel((1,0)),30000)
                self.assertLess(image.getpixel((0,0)),image.getpixel((1,0)))

    def test_gray16_jpeg_maps_full_range_instead_of_clipping(self):
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder);source=root/'gray.png'
            values=[0,1000,32000,65535]
            row=b''.join(struct.pack('<H',value)*100 for value in values)
            Image.frombytes('I;16',(400,10),row*10).save(source)
            target,*_=convert_image(source,root,'JPEG',quality=95)
            with Image.open(target) as image:
                levels=[image.getpixel((i*100+50,5))[0] for i in range(4)]
            for actual,expected in zip(levels,[0,4,125,255]):
                self.assertLessEqual(abs(actual-expected),3)

    def test_big_endian_gray16_tiff_converts_without_losing_samples(self):
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder);source=root/'gray.tiff';values=[0,1000,32000,65535]
            Image.frombytes('I;16B',(4,1),struct.pack('>4H',*values)).save(source)
            target,*_=convert_image(source,root,'PNG')
            with Image.open(target) as image:
                self.assertEqual([image.getpixel((x,0)) for x in range(4)],values)

    def test_unsupported_rgb16_png_fails_without_creating_output(self):
        def chunk(kind,data):
            return struct.pack('!I',len(data))+kind+data+struct.pack('!I',zlib.crc32(kind+data))
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder);source=root/'rgb16.png'
            source.write_bytes(b'\x89PNG\r\n\x1a\n'+
                chunk(b'IHDR',struct.pack('!IIBBBBB',1,1,16,2,0,0,0))+
                chunk(b'IDAT',zlib.compress(b'\0'+struct.pack('!3H',1000,32000,65535)))+
                chunk(b'IEND',b''))
            with self.assertRaisesRegex(ValueError,'16 位彩色 PNG'):
                convert_image(source,root,'PNG')
            self.assertEqual(list(root.iterdir()),[source])

    def test_small_ico_keeps_content_at_original_size(self):
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder);source=root/'tiny.png'
            Image.new('RGBA',(8,4),'red').save(source)
            target,size,*_=convert_image(source,root,'ICO',16,16)
            self.assertEqual(size,(8,8))
            with Image.open(target) as image:
                self.assertEqual(image.ico.sizes(),{(8,8)})
                self.assertEqual(image.getchannel('A').getbbox(),(0,2,8,6))

    def test_ico_frames_obey_both_dimension_limits(self):
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder);source=root/'wide.png'
            Image.new('RGBA',(400,200),'red').save(source)
            for width,height,expected in [(64,32,32),(50,0,50),(0,24,24),(0,0,256)]:
                with self.subTest(width=width,height=height):
                    target,size,*_=convert_image(source,root,'ICO',width,height)
                    self.assertEqual(size,(expected,expected))
                    with Image.open(target) as image:
                        self.assertTrue(all(w<=expected and h<=expected for w,h in image.ico.sizes()))
                        self.assertIn((expected,expected),image.ico.sizes())
