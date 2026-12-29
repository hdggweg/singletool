from responsive import FlowFrame
import tkinter as tk
from tkinter import messagebox
import customtkinter as ctk
from styled_controls import ChevronOptionMenu
from timing import CITIES, city_time, duration_text, Stopwatch, Countdown
from analog_clock import AnalogClock
from network_clock import NetworkClock
import theme

BG, PANEL, FG, MUTED = '#ffffff', '#f7f7f8', '#202123', '#77797e'

class TimeTools:
    def time_page(self, page):
        t = theme.current()
        self.time_frames = {}
        self.time_tabs = ctk.CTkSegmentedButton(page, values=['动态时钟', '世界时钟', '秒表', '倒计时', '番茄钟'], command=self.select_time_tab,
            fg_color=t['seg_bg'], selected_color=t['seg_selected'], selected_hover_color=t['seg_selected_hover'], unselected_color=t['seg_bg'],
            unselected_hover_color=t['seg_hover'], text_color=t['fg'], text_color_disabled=t['muted'], height=40,
            font=('Microsoft YaHei UI',13))
        self.time_tabs.pack(anchor='w', pady=(0,22))
        sync_row = FlowFrame(page, fg_color='transparent')
        sync_row.pack(fill='x', pady=(0,12))
        self.network_clock = NetworkClock()
        self.time_source = self.label(sync_row, self.network_clock.message, size=11, color=MUTED)
        self.time_source.pack(side='left')
        self.time_sync_button = self.button(sync_row, '立即校时', self.sync_clock)
        self.time_sync_button.configure(width=88, height=30, font=('Microsoft YaHei UI',11))
        self.time_sync_button.pack(side='left')
        self.time_container = ctk.CTkFrame(page, fg_color=t['bg'])
        self.time_container.pack(fill='both', expand=True)
        self.select_time_tab('动态时钟')
        self.clock_sync_tick()

    def sync_clock(self):
        if self.network_clock.start_sync():
            self.time_sync_button.configure(state='disabled')
            self.time_source.configure(text=self.network_clock.message)

    def clock_sync_tick(self):
        clock = self.network_clock
        if clock.pending:
            clock.poll()
        if not clock.pending and clock.monotonic() >= clock.next_sync:
            self.sync_clock()
        if self.time_source.cget('text') != clock.message:
            self.time_source.configure(text=clock.message)
            if hasattr(self,'world_cards'): self.update_world()
        state = 'disabled' if clock.pending else 'normal'
        if self.time_sync_button.cget('state') != state:
            self.time_sync_button.configure(state=state)
        self.after(500, self.clock_sync_tick)

    def select_time_tab(self, name):
        builders = {'动态时钟': self.analog_page, '世界时钟': self.world_page, '秒表': self.stopwatch_page, '倒计时': self.countdown_page, '番茄钟': self.pomodoro_page}
        self.time_tabs.set(name)
        for frame in self.time_frames.values(): frame.pack_forget()
        if name not in self.time_frames:
            frame = ctk.CTkFrame(self.time_container, fg_color=theme.current()['bg'])
            self.time_frames[name] = frame
            builders[name](frame)
        self.time_frames[name].pack(fill='both', expand=True)
        self.after(80,self.queue_layout)

    def analog_page(self,page):
        self.heading(page,'动态时钟', '查看本地或世界各地的时间。')
        row=FlowFrame(page,fg_color='transparent')
        row.pack(fill='x',pady=(0,12))
        t = theme.current()
        self.clock_city=ChevronOptionMenu(row,values=['本地时间']+list(CITIES),height=38,
            font=('Microsoft YaHei UI',12),command=lambda value:self.analog_face.update_hands())
        self.clock_city.pack(side='left')
        self.clock_city.set('本地时间')
        card=ctk.CTkFrame(page,fg_color=t['panel'],corner_radius=22)
        card.pack(fill='both',expand=True)
        self.clock_digital=self.label(card,'',size=28)
        self.clock_digital.pack(pady=(16,0))
        self.clock_date=self.label(card,'',size=12,color=MUTED)
        self.clock_date.pack(pady=(0,4))
        def now():
            city=self.clock_city.get()
            value=self.network_clock.now()
            return value.astimezone() if city=='本地时间' else city_time(city,value)
        def display(value):
            text=value.strftime('%H:%M:%S')
            offset=value.strftime('%z')
            date_text=f'{value:%Y-%m-%d}  周{"一二三四五六日"[value.weekday()]}  ·  UTC{offset[:3]}:{offset[3:]}'
            if self.clock_digital.cget('text')!=text:
                self.clock_digital.configure(text=text)
            if self.clock_date.cget('text')!=date_text:
                self.clock_date.configure(text=date_text)
        self.analog_face=AnalogClock(card,now=now,on_time=display)
        self.analog_face.pack(fill='both',expand=True,padx=12,pady=(0,12))
        self.label(page,'优先联网校时，失败自动使用电脑时间；仅校准软件内的时钟显示。',size=11,color=MUTED,wraplength=740).pack(anchor='w',pady=(12,0))

    def world_page(self, page):
        self.heading(page, '世界时钟', '查看各时区时间与日期，自动处理夏令时。')
        row = FlowFrame(page, fg_color='transparent')
        row.pack(fill='x', pady=(0,20))
        t = theme.current()
        self.city_picker = ChevronOptionMenu(row, values=list(CITIES), height=40)
        self.city_picker.pack(side='left', padx=(0,12))
        self.button(row, '添加城市  ＋', self.add_city, True).pack(side='left')
        self.world_grid = ctk.CTkScrollableFrame(page, fg_color=t['bg'])
        self.world_grid.pack(fill='both', expand=True)
        self.world_grid.bind('<Configure>', lambda e: self.layout_cities(), add='+')
        self.world_grid.bind('<Map>', lambda e: self.update_world(force=True), add='+')
        for col in range(2): self.world_grid.grid_columnconfigure(col, weight=1, uniform='city')
        self.world_cards = {}
        for city in ['北京','东京','伦敦','纽约']: self.add_city(city)
        self.label(page, '优先使用网络时间，失败使用电脑时间。可添加最多 8 个城市，本次会话内保留。', size=12, color=MUTED, wraplength=740).pack(anchor='w', pady=(16,0))
        self.world_tick()

    def add_city(self, city=None):
        city = city or self.city_picker.get()
        if city in self.world_cards: return
        if len(self.world_cards) >= 8:
            messagebox.showinfo('城市数量', '最多同时显示 8 个城市，请先移除一个。', parent=self)
            return
        card = ctk.CTkFrame(self.world_grid, fg_color=theme.current()['panel'], corner_radius=14)
        top = ctk.CTkFrame(card, fg_color='transparent')
        top.pack(fill='x', padx=20, pady=(16,4))
        self.label(top, city, size=16, bold=True).pack(side='left')
        remove = self.button(top, '×', lambda: self.remove_city(city))
        remove.configure(width=28, height=28, fg_color='transparent')
        remove.pack(side='right')
        clock = self.label(card, '', size=34, bold=True)
        clock.pack(anchor='w', padx=20)
        date = self.label(card, '', size=13, color=MUTED)
        date.pack(anchor='w', padx=20, pady=(4,2))
        zone = self.label(card, '', size=11, color=MUTED)
        zone.pack(anchor='w', padx=20, pady=(2,18))
        self.world_cards[city] = (card, clock, date, zone)
        self.layout_cities()
        self.update_world()

    def remove_city(self, city):
        self.world_cards.pop(city)[0].destroy()
        self.layout_cities()

    def layout_cities(self):
        columns = 2 if self.world_grid.winfo_width()/self.world_grid._get_widget_scaling() >= 620 else 1
        for col in range(2): self.world_grid.grid_columnconfigure(col,weight=1 if col<columns else 0,uniform='city' if col<columns else '')
        for i, widgets in enumerate(self.world_cards.values()):
            widgets[0].grid(row=i//columns, column=i%columns, sticky='ew', padx=6, pady=6)

    def update_world(self, force=False):
        if not force and not self.world_grid.winfo_ismapped():
            return
        now = self.network_clock.now()
        local_date = now.astimezone().date()
        for city, (_, clock, date, zone) in self.world_cards.items():
            value = city_time(city, now)
            offset = value.strftime('%z')
            day = (value.date() - local_date).days
            relation = '与本地同日' if day == 0 else ('比本地晚一天' if day > 0 else '比本地早一天')
            clock_text = value.strftime('%H:%M:%S')
            date_text = f'{value:%Y-%m-%d}  周{"一二三四五六日"[value.weekday()]}'
            zone_text = f'UTC{offset[:3]}:{offset[3:]} · {relation}' + (' · 夏令时' if value.dst() else '')
            if clock.cget('text') != clock_text: clock.configure(text=clock_text)
            if date.cget('text') != date_text: date.configure(text=date_text)
            if zone.cget('text') != zone_text: zone.configure(text=zone_text)

    def world_tick(self):
        self.update_world()
        self.after(1000, self.world_tick)

    def stopwatch_page(self, page):
        self.heading(page, '秒表', '支持暂停、继续和分段记录，切换页面后继续计时。')
        self.stopwatch = Stopwatch()
        card = self.card(page)
        self.label(card, '秒表 / STOPWATCH', size=12, color=MUTED).pack(anchor='w', padx=26, pady=(22,10))
        self.stopwatch_display = self.label(card, '00:00:00.000', size=48, bold=True)
        self.stopwatch_display.pack(anchor='w', padx=26, pady=(0,24))
        self.stopwatch_display.bind('<Map>', lambda event: self.render_stopwatch(), add='+')
        row = FlowFrame(page, fg_color='transparent')
        row.pack(fill='x', pady=(4,22))
        self.sw_toggle = self.button(row, '开始计时  →', self.toggle_stopwatch, True)
        self.sw_toggle.pack(side='left', padx=(0,12))
        self.sw_lap = self.button(row, '记录分段', self.lap_stopwatch)
        self.sw_lap.pack(side='left', padx=(0,12))
        self.sw_lap.configure(state='disabled')
        self.sw_copy = self.button(row, '复制分段', self.copy_stopwatch_laps)
        self.sw_copy.pack(side='left', padx=(0,12))
        self.sw_copy.configure(state='disabled')
        self.button(row, '重置', self.reset_stopwatch).pack(side='left')
        self.label(page, '分段记录 / 单段用时 / 累计用时', size=13, color=MUTED).pack(anchor='w', pady=(0,10))
        self.lap_list = ctk.CTkScrollableFrame(page, fg_color=theme.current()['panel'], corner_radius=14)
        self.lap_list.pack(fill='both', expand=True)
        self.lap_empty = self.label(self.lap_list, '点击“记录分段”开始记录。', size=13, color=MUTED)
        self.lap_empty.pack(anchor='w', padx=18, pady=18)
        self.label(page, '关闭应用后停止计时，记录仅在本次会话中保留。', size=12, color=MUTED).pack(anchor='w', pady=(16,0))
        self.stopwatch_tick()

    def toggle_stopwatch(self):
        if self.stopwatch.running:
            self.stopwatch.pause()
            self.sw_toggle.configure(text='继续计时  →')
        else:
            self.stopwatch.start()
            self.sw_toggle.configure(text='暂停计时')
        self.sw_lap.configure(state='normal' if self.stopwatch.running else 'disabled')
        self.render_stopwatch()

    def lap_stopwatch(self):
        result = self.stopwatch.lap()
        if result is None: return
        self.lap_empty.pack_forget()
        number = len(self.stopwatch.laps)
        self.sw_copy.configure(state='normal')
        self.label(self.lap_list, f'#{number:02}         {duration_text(result[0], True)}         {duration_text(result[1], True)}', size=14).pack(anchor='w', padx=18, pady=10)
        self.lap_list._parent_canvas.yview_moveto(1)

    def copy_stopwatch_laps(self):
        if not self.stopwatch.laps: return
        lines = [f'#{i:02}  单段 {duration_text(split, True)}  累计 {duration_text(total, True)}'
                 for i, (split, total) in enumerate(self.stopwatch.laps, 1)]
        try:
            self.clipboard_clear()
            self.clipboard_append('\n'.join(lines))
            self.sw_copy.configure(text='已复制分段')
            self.after(1500, lambda: self.sw_copy.winfo_exists() and self.sw_copy.configure(text='复制分段'))
        except tk.TclError:
            messagebox.showerror('复制失败', '剪贴板暂时不可用，请重试。', parent=self)

    def reset_stopwatch(self):
        if self.stopwatch.elapsed > 0 and not messagebox.askokcancel('重置秒表', '清除当前计时及所有分段记录？', parent=self): return
        self.stopwatch.reset()
        self.sw_toggle.configure(text='开始计时  →')
        self.sw_lap.configure(state='disabled')
        self.sw_copy.configure(state='disabled', text='复制分段')
        for child in self.lap_list.winfo_children():
            if child != self.lap_empty: child.destroy()
        self.lap_empty.pack(anchor='w', padx=18, pady=18)
        self.stopwatch_display.configure(text='00:00:00.000')

    def render_stopwatch(self):
        if not self.stopwatch_display.winfo_ismapped() or self.state() == 'iconic':
            return False
        text = duration_text(self.stopwatch.elapsed, True)
        if self.stopwatch_display.cget('text') != text:
            self.stopwatch_display.configure(text=text)
        return True

    def stopwatch_tick(self):
        visible = self.render_stopwatch()
        self.after(50 if visible and self.stopwatch.running else 250, self.stopwatch_tick)

    def countdown_page(self, page):
        self.heading(page, '倒计时', '支持暂停、继续，到时弹窗并播放系统提示音。')
        self.countdown = Countdown()
        card = self.card(page)
        self.label(card, '倒计时 / COUNTDOWN', size=12, color=MUTED).pack(anchor='w', padx=26, pady=(22,10))
        self.cd_display = self.label(card, '00:05:00', size=54, bold=True)
        self.cd_display.pack(anchor='w', padx=26, pady=(0,24))
        self.cd_display.bind('<Map>', lambda e: self.render_countdown(), add='+')
        inputs = FlowFrame(page, fg_color='transparent')
        inputs.pack(fill='x', pady=(8,20))
        self.cd_fields, self.cd_entries = [], []
        t = theme.current()
        for value, unit in [('0','小时'),('5','分钟'),('0','秒')]:
            group = ctk.CTkFrame(inputs, fg_color='transparent')
            group.pack(side='left')
            variable = tk.StringVar(value=value)
            entry = ctk.CTkEntry(group, textvariable=variable, width=80, height=42, corner_radius=9, fg_color=t['panel'], text_color=t['fg'], border_color=t['border'], font=('Microsoft YaHei UI',17), justify='center')
            entry.pack(side='left')
            self.label(group, unit, size=13, color=MUTED).pack(side='left', padx=(8,16))
            self.cd_fields.append(variable)
            self.cd_entries.append(entry)
        row = FlowFrame(page, fg_color='transparent')
        row.pack(fill='x', pady=(0,22))
        self.cd_toggle = self.button(row, '开始倒计时  →', self.toggle_countdown, True)
        self.cd_toggle.pack(side='left', padx=(0,12))
        self.button(row, '重置', self.reset_countdown).pack(side='left')
        self.cd_status = self.label(page, '设置时长后点击开始。', size=13, color='#4e655d')
        self.cd_status.pack(anchor='w', pady=(0,20))
        self.label(page, '切换页面或最小化后仍会计时。关闭应用后无法提醒。\n电脑睡眠时无法弹窗，唤醒后会检查是否到时。提示音取决于系统声音设置。', size=12, color=MUTED, wraplength=740).pack(anchor='w')
        self.countdown_tick()

    def toggle_countdown(self):
        if self.countdown.running:
            # Check expiry before pausing so an overdue timer still notifies.
            if self.countdown.poll(): self.countdown_finished(); return
            self.countdown.pause()
            self.cd_toggle.configure(text='继续倒计时  →')
            self.cd_status.configure(text='已暂停。点击继续，或重置后修改时长。')
            return
        try:
            if self.countdown.remaining > 0:
                self.countdown.start()
            else:
                raw = [v.get().strip() for v in self.cd_fields]
                if not any(raw): raise ValueError('请填写倒计时时长')
                try:
                    h, m, s = (int(item) if item else 0 for item in raw)
                except ValueError:
                    raise ValueError('小时、分钟和秒必须是有效整数') from None
                if not (0 <= h <= 99 and 0 <= m <= 59 and 0 <= s <= 59): raise ValueError('小时范围为 0–99，分钟和秒范围为 0–59')
                self.countdown.start(h*3600 + m*60 + s)
            for entry in self.cd_entries: entry.configure(state='disabled')
            self.cd_toggle.configure(text='暂停倒计时')
            self.cd_status.configure(text='倒计时进行中…')
        except ValueError as exc:
            messagebox.showerror('请检查时长', str(exc), parent=self)

    def reset_countdown(self):
        self.countdown.reset()
        for entry in self.cd_entries: entry.configure(state='normal')
        self.cd_toggle.configure(text='开始倒计时  →')
        self.cd_display.configure(text='00:00:00')
        self.cd_status.configure(text='已重置，可修改时长后重新开始。')

    def countdown_finished(self):
        self.cd_display.configure(text='00:00:00')
        self.cd_toggle.configure(text='再次开始  →')
        for entry in self.cd_entries: entry.configure(state='normal')
        self.cd_status.configure(text='时间到！倒计时已完成。')
        self.bell()
        self.after_idle(lambda: messagebox.showinfo('倒计时完成', '时间到！你设置的倒计时已结束。', parent=self))

    def render_countdown(self):
        if self.countdown.running or self.countdown.remaining > 0:
            text = duration_text(self.countdown.remaining)
            if self.cd_display.cget('text') != text:
                self.cd_display.configure(text=text)

    def countdown_tick(self):
        if self.countdown.poll(): self.countdown_finished()
        if self.cd_display.winfo_ismapped():
            self.render_countdown()
        self.after(100, self.countdown_tick)
