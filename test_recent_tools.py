import tempfile
import unittest
from pathlib import Path
from recent_tools import clean_recent,read_recent,write_recent,visit_recent

class RecentTests(unittest.TestCase):
    def test_order_and_limit(self):
        values=[]
        for item in ['a','b','c','d','e','f','c']:values=visit_recent(values,item)
        self.assertEqual(values,['c','f','e','d','b'])

    def test_persistence_and_clear(self):
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder)/'recent-tools.json'
            write_recent(path,['b','a'])
            self.assertEqual(read_recent(path,{'a','b'}),['b','a'])
            write_recent(path,[])
            self.assertEqual(read_recent(path,{'a','b'}),[])

    def test_corruption_and_removed_tools(self):
        self.assertEqual(clean_recent(['a',{},'removed','a','b'],{'a','b'}),['a','b'])
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder)/'recent-tools.json';path.write_text('invalid')
            self.assertEqual(read_recent(path,{'a'}),[])

if __name__=='__main__':unittest.main()
