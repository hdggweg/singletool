import unittest
from search_utils import rank_records
from shortcuts import SHORTCUTS

class SearchTests(unittest.TestCase):
    def test_shortcuts_function_pinyin_initials_and_key_normalization(self):
        for query in ['区域截图','jietu','jt','WIN+SHIFT+S', 'windows shift s']:
            results = rank_records(SHORTCUTS, query)
            self.assertIn('Win + Shift + S', [r['name'] for r in results], query)
        self.assertEqual(rank_records(SHORTCUTS, 'WIN+SHIFT+S')[0]['name'], 'Win + Shift + S')
        self.assertEqual(rank_records(SHORTCUTS, 'Control C')[0]['name'], 'Ctrl + C')

    def test_typo_subsequence_multi_term_and_empty_results(self):
        records = [{'name':'Hosts 管理','description':'编辑域名映射 备份 hosts'}, {'name':'时间工具','description':'世界时钟 秒表 倒计时'}]
        for query in ['hots','域映','HOSTS 备份']:
            self.assertEqual(rank_records(records,query)[0]['name'],'Hosts 管理')
        self.assertEqual(rank_records(records, 'miaobiao')[0]['name'],'时间工具')
        self.assertEqual(rank_records(records,'不存在的超级工具xyz'),[])
        self.assertEqual(rank_records(records,'  '),records)

    def test_categories_can_filter_before_search(self):
        records = [r for r in SHORTCUTS if r['category']=='文件管理']
        results = rank_records(records,'新建')
        self.assertTrue(results)
        self.assertTrue(all(r['category']=='文件管理' for r in results))

if __name__ == '__main__': unittest.main()
