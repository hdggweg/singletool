import tempfile
import unittest
from pathlib import Path
import theme


class ThemeTests(unittest.TestCase):
    def setUp(self):
        self.prev = theme.current_name()

    def tearDown(self):
        theme.set_theme(self.prev)

    def test_all_themes_have_complete_tokens(self):
        required = set(theme.THEMES[theme.DEFAULT_THEME].keys())
        for name in theme.THEME_ORDER:
            self.assertIn(name, theme.THEMES)
            pal = theme.THEMES[name]
            self.assertEqual(set(pal.keys()), required)
            self.assertEqual(len(pal['wheel_slices']), 4)

    def test_set_theme_and_fallback(self):
        old, new = theme.set_theme('玻璃磨砂')
        self.assertEqual(new['name'], '玻璃磨砂')
        self.assertTrue(new['glass'])
        _, dark_glass = theme.set_theme('暗夜磨砂')
        self.assertTrue(dark_glass['glass'])
        self.assertEqual(dark_glass['appearance'], 'dark')
        _, sage = theme.set_theme('青瓷绿')
        self.assertEqual(sage['name'], '青瓷绿')
        self.assertEqual(theme.current_name(), '青瓷绿')
        _, fallback = theme.set_theme('不存在的主题')
        self.assertEqual(fallback['name'], theme.DEFAULT_THEME)

    def test_theme_persistence_roundtrip(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'theme.json'
            self.assertEqual(theme.load_theme_name(path), theme.DEFAULT_THEME)
            theme.save_theme_name(path, '静谧黑')
            self.assertEqual(theme.load_theme_name(path), '静谧黑')
            path.write_text('{"theme": "invalid"}', encoding='utf-8')
            self.assertEqual(theme.load_theme_name(path), theme.DEFAULT_THEME)
