from responsive import FlowFrame
from shortcut_list import ShortcutList
import tkinter as tk
import webbrowser
import customtkinter as ctk
from styled_controls import ChevronOptionMenu
from shortcuts import SHORTCUTS, SOURCE, CHECKED
from search_utils import rank_records
import theme

BG, PANEL, FG, MUTED = '#ffffff', '#f7f7f8', '#202123', '#77797e'

class LookupTools:
    def shortcuts_page(self, page):
        self.heading(page, '快捷键查询', '按功能、按键、拼音或首字母查找 Windows 11 默认快捷键。')
        self.label(page, '搜索功能或按键，例如：截图 / jietu / jt / Win Shift S', size=12, color=MUTED).pack(anchor='w', pady=(0,8))
        row = FlowFrame(page, fg_color='transparent')
        row.pack(fill='x', pady=(0,14))
        t = theme.current()
        self.shortcut_query = tk.StringVar()
        self.shortcut_search = ctk.CTkEntry(row, textvariable=self.shortcut_query, placeholder_text='例如：截图 / jietu / jt / Win Shift S',
            width=280, height=42, corner_radius=10, fg_color=t['panel'], text_color=t['fg'],
            placeholder_text_color=t['muted'], border_color=t['border'], font=('Microsoft YaHei UI',13))
        self.shortcut_search.pack(side='left', padx=(0,10))
        self.shortcut_category = ChevronOptionMenu(row, values=['全部分类'] + list(dict.fromkeys(r['category'] for r in SHORTCUTS)),
            command=lambda value: self.render_shortcuts(), width=140, height=42, font=('Microsoft YaHei UI',12))
        self.shortcut_category.pack(side='left', padx=(0,10))
        clear = self.button(row, '清空', lambda: self.shortcut_query.set(''))
        clear.configure(width=64)
        clear.pack(side='left')
        self.shortcut_count = self.label(page, '', size=12, color=MUTED)
        self.shortcut_count.pack(anchor='w', pady=(0,10))
        self.shortcut_results = ShortcutList(page,self.copy_shortcut)
        self.shortcut_results.pack(fill='both', expand=True)
        self.shortcut_debounce = None
        self.shortcut_query.trace_add('write', self.queue_shortcut_search)
        self.shortcut_search.bind('<Escape>', lambda e: self.shortcut_query.set(''))
        self.label(page, 'Win 指 Windows 徽标键。实际效果可能因系统版本、键盘、应用及自定义设置而不同。\n离线参考库，不读取本机改键配置；这里只查询和复制，不会执行快捷键。', size=11, color=MUTED, wraplength=740).pack(anchor='w', pady=(12,4))
        source = self.label(page, f'来源：Microsoft 官方文档  ↗  ·  核对于 {CHECKED}', size=11, color='#17876b')
        source.configure(cursor='hand2')
        source.pack(anchor='w')
        source.bind('<Button-1>', lambda e: webbrowser.open(SOURCE))

    def queue_shortcut_search(self, *args):
        if self.shortcut_debounce is not None: self.after_cancel(self.shortcut_debounce)
        self.shortcut_debounce = self.after(150, self.render_shortcuts)

    def render_shortcuts(self):
        self.shortcut_debounce = None
        category = self.shortcut_category.get()
        records = [r for r in SHORTCUTS if category == '全部分类' or r['category'] == category]
        results = rank_records(records, self.shortcut_query.get())
        self.shortcut_count.configure(text=f'找到 {len(results)} 条  /  共 {len(SHORTCUTS)} 条')
        self.shortcut_results.set_records(results)

    def copy_shortcut(self, keys):
        try:
            self.clipboard_clear()
            self.clipboard_append(keys)
            self.shortcut_count.configure(text=f'已复制 {keys}')
        except tk.TclError:
            self.shortcut_count.configure(text='剪贴板暂时不可用，请重试。')
