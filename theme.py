"""Centralized Apple-inspired minimalist & frosted-glass theme palettes and persistence."""
import json
from pathlib import Path

THEMES = {
    '玻璃磨砂': {
        'name': '玻璃磨砂',
        'appearance': 'light',
        'glass': True,
        'swatch': 'linear-gradient(135deg, #b8d6ff 0%, #e0c8ff 50%, #b4efe0 100%)',
        'swatch_hex': '#dbe9ff',
        'swatch_border': '#9ab8e6',
        'win_bg': '#dde7f6',
        'bg': 'transparent',
        'panel': 'rgba(255, 255, 255, 0.38)',
        'surface': 'rgba(255, 255, 255, 0.46)',
        'fg': '#141518',
        'muted': '#4c515c',
        'status': '#14664b',
        'accent_text': '#0062cc',
        'border': 'rgba(255, 255, 255, 0.72)',
        'divider': 'rgba(255, 255, 255, 0.45)',
        'btn_bg': 'rgba(255, 255, 255, 0.50)',
        'btn_hover': 'rgba(255, 255, 255, 0.76)',
        'btn_fg': '#141518',
        'primary_bg': 'rgba(24, 26, 32, 0.88)',
        'primary_hover': 'rgba(42, 45, 54, 0.94)',
        'primary_fg': '#ffffff',
        'seg_bg': 'rgba(255, 255, 255, 0.34)',
        'seg_selected': 'rgba(255, 255, 255, 0.86)',
        'nav_active': 'rgba(255, 255, 255, 0.68)',
        'nav_hover': 'rgba(255, 255, 255, 0.38)',
        'wheel_slices': ('#ffffff', '#eef4fc', '#e2ebf8', '#f5f8fd'),
    },
    '极简白': {
        'name': '极简白',
        'appearance': 'light',
        'glass': False,
        'swatch': '#ffffff',
        'swatch_hex': '#ffffff',
        'swatch_border': '#c8cbd0',
        'win_bg': '#ffffff',
        'bg': '#ffffff',
        'panel': '#f5f5f7',
        'surface': '#fbfbfd',
        'fg': '#1d1d1f',
        'muted': '#6e6e73',
        'status': '#286853',
        'accent_text': '#177a63',
        'border': '#e5e5ea',
        'divider': '#ebebef',
        'btn_bg': '#f0f0f3',
        'btn_hover': '#e5e5ea',
        'btn_fg': '#1d1d1f',
        'primary_bg': '#1d1d1f',
        'primary_hover': '#333336',
        'primary_fg': '#ffffff',
        'seg_bg': '#ededf0',
        'seg_selected': '#ffffff',
        'nav_active': '#e6e6eb',
        'nav_hover': '#ececf0',
        'wheel_slices': ('#ffffff', '#f4f4f6', '#e9eaee', '#f9f9fb'),
    },
    '暖米白': {
        'name': '暖米白',
        'appearance': 'light',
        'glass': False,
        'swatch': '#efe5d6',
        'swatch_hex': '#efe5d6',
        'swatch_border': '#cbbca5',
        'win_bg': '#faf7f2',
        'bg': '#faf7f2',
        'panel': '#f2ede4',
        'surface': '#f7f3ec',
        'fg': '#2a241f',
        'muted': '#786f65',
        'status': '#4d6650',
        'accent_text': '#855634',
        'border': '#e4ddd2',
        'divider': '#ebe4da',
        'btn_bg': '#ebe5db',
        'btn_hover': '#e1d9cd',
        'btn_fg': '#2a241f',
        'primary_bg': '#362d25',
        'primary_hover': '#4b3f35',
        'primary_fg': '#faf7f2',
        'seg_bg': '#e8e1d6',
        'seg_selected': '#fcfaf6',
        'nav_active': '#e4dccf',
        'nav_hover': '#eae3d8',
        'wheel_slices': ('#faf7f2', '#f2ede4', '#e8e1d6', '#f6f2eb'),
    },
    '青瓷绿': {
        'name': '青瓷绿',
        'appearance': 'light',
        'glass': False,
        'swatch': '#d2e6dc',
        'swatch_hex': '#d2e6dc',
        'swatch_border': '#9ec2b0',
        'win_bg': '#f5faf7',
        'bg': '#f5faf7',
        'panel': '#ebf3ee',
        'surface': '#f0f7f3',
        'fg': '#192b24',
        'muted': '#5c7369',
        'status': '#256651',
        'accent_text': '#1c6b54',
        'border': '#d8e6de',
        'divider': '#e2ede7',
        'btn_bg': '#e2eee7',
        'btn_hover': '#d5e5dc',
        'btn_fg': '#192b24',
        'primary_bg': '#1f4638',
        'primary_hover': '#2b5c4b',
        'primary_fg': '#f5faf7',
        'seg_bg': '#dfece5',
        'seg_selected': '#f9fcfa',
        'nav_active': '#dae8e0',
        'nav_hover': '#e3efe8',
        'wheel_slices': ('#f5faf7', '#e9f2ed', '#dce9e2', '#f0f6f3'),
    },
    '雾霭蓝': {
        'name': '雾霭蓝',
        'appearance': 'light',
        'glass': False,
        'swatch': '#d3e0f2',
        'swatch_hex': '#d3e0f2',
        'swatch_border': '#9db4d4',
        'win_bg': '#f6f9fc',
        'bg': '#f6f9fc',
        'panel': '#ecf1f8',
        'surface': '#f1f5fb',
        'fg': '#1b2536',
        'muted': '#606e85',
        'status': '#2f587a',
        'accent_text': '#255791',
        'border': '#dae3f0',
        'divider': '#e3eaf4',
        'btn_bg': '#e3ebf5',
        'btn_hover': '#d6e1ef',
        'btn_fg': '#1b2536',
        'primary_bg': '#233a5c',
        'primary_hover': '#314d78',
        'primary_fg': '#f6f9fc',
        'seg_bg': '#dfe7f3',
        'seg_selected': '#fafcff',
        'nav_active': '#dbe4f1',
        'nav_hover': '#e3ebf6',
        'wheel_slices': ('#f6f9fc', '#ebf0f8', '#dee7f3', '#f1f5fa'),
    },
    '静谧黑': {
        'name': '静谧黑',
        'appearance': 'dark',
        'glass': False,
        'swatch': '#25272d',
        'swatch_hex': '#25272d',
        'swatch_border': '#555a66',
        'win_bg': '#16171a',
        'bg': '#16171a',
        'panel': '#1f2126',
        'surface': '#24262c',
        'fg': '#f2f3f7',
        'muted': '#9499a6',
        'status': '#6ec4a7',
        'accent_text': '#66c2a4',
        'border': '#2f323b',
        'divider': '#272930',
        'btn_bg': '#2a2d34',
        'btn_hover': '#353942',
        'btn_fg': '#f2f3f7',
        'primary_bg': '#f2f3f7',
        'primary_hover': '#dadce3',
        'primary_fg': '#16171a',
        'seg_bg': '#262930',
        'seg_selected': '#383c46',
        'nav_active': '#2e313a',
        'nav_hover': '#262931',
        'wheel_slices': ('#212328', '#292c33', '#1d1f24', '#2e3139'),
    },
    '暗夜磨砂': {
        'name': '暗夜磨砂',
        'appearance': 'dark',
        'glass': True,
        'swatch': 'linear-gradient(135deg, #27447a 0%, #4b2d7a 50%, #1d5e58 100%)',
        'swatch_hex': '#232b42',
        'swatch_border': '#66759c',
        'win_bg': '#0f1320',
        'bg': 'transparent',
        'panel': 'rgba(18, 22, 34, 0.46)',
        'surface': 'rgba(28, 33, 50, 0.48)',
        'fg': '#f5f7fc',
        'muted': '#a9b2c7',
        'status': '#78dfb8',
        'accent_text': '#76baff',
        'border': 'rgba(255, 255, 255, 0.18)',
        'divider': 'rgba(255, 255, 255, 0.12)',
        'btn_bg': 'rgba(255, 255, 255, 0.11)',
        'btn_hover': 'rgba(255, 255, 255, 0.20)',
        'btn_fg': '#f5f7fc',
        'primary_bg': 'rgba(245, 247, 252, 0.92)',
        'primary_hover': '#ffffff',
        'primary_fg': '#12151f',
        'seg_bg': 'rgba(255, 255, 255, 0.10)',
        'seg_selected': 'rgba(255, 255, 255, 0.24)',
        'nav_active': 'rgba(255, 255, 255, 0.18)',
        'nav_hover': 'rgba(255, 255, 255, 0.10)',
        'wheel_slices': ('#22283a', '#2c334a', '#1d2232', '#343c56'),
    },
}

THEME_ORDER = ('玻璃磨砂', '暗夜磨砂', '极简白', '暖米白', '青瓷绿', '雾霭蓝', '静谧黑')
DEFAULT_THEME = '玻璃磨砂'

_active_name = DEFAULT_THEME


def current_name():
    return _active_name


def current():
    return THEMES[_active_name]


def set_theme(name):
    global _active_name
    if name not in THEMES:
        name = DEFAULT_THEME
    old = THEMES[_active_name]
    _active_name = name
    return old, THEMES[_active_name]


def load_theme_name(path):
    try:
        data = json.loads(Path(path).read_text(encoding='utf-8'))
        name = data.get('theme', DEFAULT_THEME) if isinstance(data, dict) else DEFAULT_THEME
        return name if name in THEMES else DEFAULT_THEME
    except (OSError, ValueError, TypeError):
        return DEFAULT_THEME


def save_theme_name(path, name):
    if name not in THEMES:
        return
    try:
        p = Path(path)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps({'theme': name}, ensure_ascii=False), encoding='utf-8')
    except OSError:
        pass
