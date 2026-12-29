import csv
from pathlib import Path
from tkinter import messagebox,filedialog,TclError,StringVar
import customtkinter as ctk
from lottery import Lottery,NumberLottery,WheelLottery,parse_names,parse_import_names,parse_wheel_text,format_draw_number
from responsive import FlowFrame
from lottery_presenter import LotteryPresentation
import theme

BG,PANEL,FG,MUTED='#ffffff','#f7f7f8','#202123','#77797e'


class LotteryTools(LotteryPresentation):
    def lottery_page(self,page):
        t=theme.current()
        self.heading(page,'随机抽奖','支持名单抽奖、数字抽奖或自定义比例轮盘抽奖。')
        self.lottery=Lottery()
        self.number_lottery=NumberLottery()
        self.wheel_lottery=WheelLottery()
        mode_row=FlowFrame(page,fg_color='transparent');mode_row.pack(fill='x',pady=(0,12))
        self.lottery_mode=ctk.CTkSegmentedButton(mode_row,values=['名单抽奖','数字抽奖','轮盘抽奖'],command=self.select_lottery_mode,
            fg_color=t['seg_bg'],selected_color=t['seg_selected'],selected_hover_color=t['seg_selected_hover'],unselected_color=t['seg_bg'],
            unselected_hover_color=t['seg_hover'],text_color=t['fg'],height=38,font=('Microsoft YaHei UI',13))
        self.lottery_mode.pack(side='left');self.lottery_mode.set('名单抽奖')
        self.button(mode_row,'全屏舞台 · F11',self.open_lottery_stage).pack(side='left')
        self.lottery_count_job=None
        self.lottery_sources=ctk.CTkFrame(page,fg_color='transparent');self.lottery_sources.pack(fill='x')
        self.lottery_names_area=ctk.CTkFrame(self.lottery_sources,fg_color='transparent')
        self.lottery_names_area.pack(fill='x')
        names_bar=FlowFrame(self.lottery_names_area,fg_color='transparent');names_bar.pack(fill='x',pady=(0,6))
        self.lottery_import_names=self.button(names_bar,'导入名单',self.import_lottery_names)
        self.lottery_import_names.pack(side='left')
        self.lottery_clear_names=self.button(names_bar,'清空名单',self.clear_lottery_names)
        self.lottery_clear_names.pack(side='left')
        self.label(self.lottery_names_area,'每行一位，自动忽略空行及重复项；同名人员请加编号区分。',size=12,color=MUTED).pack(anchor='w',pady=(0,8))
        self.lottery_input=ctk.CTkTextbox(self.lottery_names_area,height=150,fg_color=t['panel'],text_color=t['fg'],corner_radius=12,
            font=('Microsoft YaHei UI',13),wrap='word')
        self.lottery_input.pack(fill='x',pady=(0,8))
        self.lottery_numbers_area=ctk.CTkFrame(self.lottery_sources,fg_color='transparent')
        self.label(self.lottery_numbers_area,'包含起止号码。例如：从 1–500 号中抽 10 个。',size=12,color=MUTED).pack(anchor='w',pady=(0,12))
        bounds=FlowFrame(self.lottery_numbers_area,fg_color='transparent');bounds.pack(fill='x',pady=(0,12))
        self.lottery_start=self.entry_group(bounds,'起始号','1',110)
        self.lottery_end=self.entry_group(bounds,'结束号','100',110)
        self.lottery_pad_zero=ctk.CTkCheckBox(bounds,text='补零对齐',command=self.on_pad_zero_changed,
            font=('Microsoft YaHei UI',12),text_color=t['fg'],fg_color=t['primary_bg'],hover_color=t['primary_hover'],border_color=t['muted'],checkmark_color=t['primary_fg'],checkbox_width=18,checkbox_height=18)
        self.lottery_pad_zero.pack(side='left',padx=(6,0))
        self.lottery_bound_vars=[]
        for entry in (self.lottery_start,self.lottery_end):
            variable=StringVar(value=entry.get());self.lottery_bound_vars.append(variable)
            variable.trace_add('write',lambda *args:self.update_lottery_counts())
            entry.configure(textvariable=variable)
        self.lottery_wheel_area=ctk.CTkFrame(self.lottery_sources,fg_color='transparent')
        self.label(self.lottery_wheel_area,'设置选项名称与比例数值（按总和自动计算占比，例如 10、20、70）。',size=12,color=MUTED).pack(anchor='w',pady=(0,8))
        wheel_bar=FlowFrame(self.lottery_wheel_area,fg_color='transparent');wheel_bar.pack(fill='x',pady=(0,8))
        self.wheel_add_button=self.button(wheel_bar,'＋ 添加选项',lambda:self.add_wheel_row('新选项','10'))
        self.wheel_add_button.pack(side='left')
        self.wheel_batch_button=self.button(wheel_bar,'批量导入',self.open_wheel_batch_dialog)
        self.wheel_batch_button.pack(side='left')
        self.wheel_clear_button=self.button(wheel_bar,'清空选项',self.clear_wheel_rows)
        self.wheel_clear_button.pack(side='left')
        self.wheel_default_button=self.button(wheel_bar,'恢复示例',self.reset_default_wheel)
        self.wheel_default_button.pack(side='left')
        self.wheel_equal_check=ctk.CTkCheckBox(wheel_bar,text='均等分配',command=self.toggle_wheel_equal,
            font=('Microsoft YaHei UI',12),text_color=t['fg'],fg_color=t['primary_bg'],hover_color=t['primary_hover'],border_color=t['muted'],checkmark_color=t['primary_fg'],checkbox_width=18,checkbox_height=18)
        self.wheel_equal_check.pack(side='left',padx=(6,0))
        self.wheel_exclude=ctk.CTkCheckBox(wheel_bar,text='抽中后排除',command=self.on_wheel_exclude_changed,
            font=('Microsoft YaHei UI',12),text_color=t['fg'],fg_color=t['primary_bg'],hover_color=t['primary_hover'],border_color=t['muted'],checkmark_color=t['primary_fg'],checkbox_width=18,checkbox_height=18)
        self.wheel_exclude.pack(side='left',padx=(6,0))
        self.wheel_rows_frame=ctk.CTkScrollableFrame(self.lottery_wheel_area,fg_color=t['panel'],corner_radius=12,height=165)
        self.wheel_rows_frame.pack(fill='x',pady=(0,8))
        self.wheel_rows=[]
        self._wheel_rows_built=False
        self.lottery_counts=self.label(page,'名单 0 人 · 可抽取 0 人',size=12,color=MUTED)
        self.lottery_counts.pack(anchor='w',pady=(0,12))
        options=FlowFrame(page,fg_color='transparent');options.pack(fill='x',pady=(0,10))
        self.lottery_options_row=options
        self.lottery_number=self.entry_group(options,'抽取数量','1',64)
        self.lottery_number_var=StringVar(value=self.lottery_number.get())
        self.lottery_number_var.trace_add('write',lambda *args:self.queue_lottery_stage_refresh())
        self.lottery_number.configure(textvariable=self.lottery_number_var)
        self.lottery_exclude=ctk.CTkCheckBox(options,text='排除之前已中奖项',command=self.update_lottery_counts,
            font=('Microsoft YaHei UI',12),text_color=t['fg'],fg_color=t['primary_bg'],hover_color=t['primary_hover'],border_color=t['muted'],checkmark_color=t['primary_fg'],checkbox_width=18,checkbox_height=18)
        self.lottery_exclude.select();self.lottery_exclude.pack(side='left')
        self.lottery_presets=[
            {'name':'三等奖','count':5,'drawn':0},
            {'name':'二等奖','count':3,'drawn':0},
            {'name':'一等奖','count':1,'drawn':0},
        ]
        self.active_preset_index=0
        self.lottery_roll_end=100
        self.build_lottery_presentation(page)
        self.select_lottery_preset(0,silent=True)
        actions=FlowFrame(page,fg_color='transparent');actions.pack(fill='x',pady=(0,10))
        self.lottery_run_button=self.button(actions,'开始抽奖',self.draw_lottery,True)
        self.lottery_run_button.pack(side='left')
        self.lottery_copy=self.button(actions,'复制中奖结果',self.copy_lottery)
        self.lottery_copy.pack(side='left');self.lottery_copy.configure(state='disabled')
        self.lottery_export_button=self.button(actions,'导出记录',self.export_lottery_history)
        self.lottery_export_button.pack(side='left');self.lottery_export_button.configure(state='disabled')
        self.lottery_reset_button=self.button(actions,'重置抽奖',self.reset_lottery)
        self.lottery_reset_button.pack(side='left')
        self.lottery_status=self.label(page,'准备就绪。',size=12,color='#4e655d')
        self.lottery_status.pack(anchor='w',pady=(0,10))
        result_header=FlowFrame(page,fg_color='transparent');result_header.pack(fill='x',pady=(0,8))
        self.label(result_header,'中奖结果',size=13,bold=True).pack(side='left',padx=(0,12))
        self.lottery_result_view=ctk.CTkSegmentedButton(result_header,values=['本轮结果','全部记录'],
            command=lambda _:self.show_lottery_result(),fg_color=t['seg_bg'],selected_color=t['seg_selected'],
            selected_hover_color=t['seg_selected_hover'],unselected_color=t['seg_bg'],unselected_hover_color=t['seg_hover'],
            text_color=t['fg'],height=30,font=('Microsoft YaHei UI',12))
        self.lottery_result_view.set('本轮结果')
        self.lottery_result_view.pack(side='left')
        self.lottery_output=self.text_result(page,150)
        self.lottery_output.pack_configure(fill='x',expand=False)
        self.label(page,'空格开始 / 停止，←/→ 全屏翻页，F11 全屏，Esc 返回设置（普通窗口中可取消本轮）。\n每轮不重复，各模式记录分开保留。名单及记录仅在本次会话保留，不上传。',size=11,color=MUTED).pack(anchor='w')
        self.lottery_input.bind('<<Modified>>',self.lottery_names_modified,add='+')
        self.lottery_input._textbox.edit_modified(False)
        self.update_lottery_counts()
        self.after_idle(self.refresh_lottery_stage)

    def active_lottery(self):
        mode=self.lottery_mode.get()
        if mode=='数字抽奖':return self.number_lottery
        if mode=='轮盘抽奖':return self.wheel_lottery
        return self.lottery

    def add_wheel_row(self,name='',weight='10',refresh=True):
        t=theme.current()
        row=ctk.CTkFrame(self.wheel_rows_frame,fg_color='transparent')
        row.pack(fill='x',padx=8,pady=4)
        name_var=StringVar(value=name)
        saved_weight=str(weight)
        equal=bool(hasattr(self,'wheel_equal_check') and self.wheel_equal_check.get())
        weight_var=StringVar(value='1' if equal else saved_weight)
        name_entry=ctk.CTkEntry(row,textvariable=name_var,height=34,fg_color=t['bg'],text_color=t['fg'],placeholder_text_color=t['muted'],border_color=t['border'],
            font=('Microsoft YaHei UI',13),placeholder_text='选项名称')
        name_entry.pack(side='left',fill='x',expand=True,padx=(0,8))
        weight_entry=ctk.CTkEntry(row,textvariable=weight_var,width=78,height=34,fg_color=t['bg'],text_color=t['fg'],placeholder_text_color=t['muted'],border_color=t['border'],
            font=('Microsoft YaHei UI',13),justify='center',placeholder_text='比例')
        if equal:
            weight_entry.configure(state='disabled')
        weight_entry.pack(side='left',padx=(0,8))
        pct_label=self.label(row,'0.0%',size=12,color=MUTED)
        pct_label.configure(width=54,anchor='e')
        pct_label.pack(side='left',padx=(0,6))
        entry_rec={'frame':row,'name_var':name_var,'weight_var':weight_var,'saved_weight':saved_weight,
                   'name_entry':name_entry,'weight_entry':weight_entry,'pct_label':pct_label}
        remove_btn=self.button(row,'×',lambda r=entry_rec:self.remove_wheel_row(r))
        remove_btn.configure(width=30,height=30,fg_color='transparent')
        remove_btn.pack(side='left')
        entry_rec['remove_btn']=remove_btn
        self.wheel_rows.append(entry_rec)
        name_var.trace_add('write',lambda *args:self.queue_wheel_update())
        weight_var.trace_add('write',lambda *args:self.queue_wheel_update())
        if refresh:
            self.update_lottery_counts()
            self.refresh_lottery_stage()

    def remove_wheel_row(self,entry_rec):
        if self.lottery_roll.busy:return
        if len(self.wheel_rows)<=1:
            self.lottery_status.configure(text='轮盘至少保留 1 个选项。');return
        self.wheel_rows.remove(entry_rec)
        entry_rec['frame'].destroy()
        self.wheel_highlight=None
        self.update_lottery_counts()
        self.refresh_lottery_stage()

    def toggle_wheel_equal(self):
        if self.lottery_roll.busy:return
        equal=bool(self.wheel_equal_check.get())
        self._wheel_syncing=True
        try:
            for rec in self.wheel_rows:
                if equal:
                    rec['saved_weight']=rec['weight_var'].get()
                    rec['weight_entry'].configure(state='normal')
                    rec['weight_var'].set('1')
                    rec['weight_entry'].configure(state='disabled')
                else:
                    rec['weight_entry'].configure(state='normal')
                    rec['weight_var'].set(rec.get('saved_weight','10'))
        finally:
            self._wheel_syncing=False
        self.wheel_highlight=None
        self.update_lottery_counts()
        self.refresh_lottery_stage()

    def format_lottery_value(self,value,model=None):
        model=model or self.active_lottery()
        if model is self.number_lottery and hasattr(self,'lottery_pad_zero'):
            try:_,end=self.lottery_bounds()
            except ValueError:end=getattr(self,'lottery_roll_end',100)
            return format_draw_number(value,end,bool(self.lottery_pad_zero.get()))
        return str(value)

    def on_pad_zero_changed(self):
        self.show_lottery_result()
        self.refresh_lottery_stage()

    def import_lottery_names(self):
        if self.lottery_roll.busy:return
        path=filedialog.askopenfilename(parent=self,title='导入名单文件',
            filetypes=[('名单文件','*.txt *.csv'),('文本文件','*.txt'),('CSV 表格','*.csv'),('所有文件','*.*')])
        if not path:return
        try:
            raw=Path(path).read_bytes()
            text=None
            for enc in ('utf-8-sig','utf-8','gb18030'):
                try:text=raw.decode(enc);break
                except UnicodeDecodeError:continue
            if text is None:raise ValueError('无法识别文件编码，请使用 UTF-8 或 GBK/GB18030 编码。')
            names=parse_import_names(text,Path(path).suffix.lower()=='.csv')
            if not names:raise ValueError('文件中未读取到有效名单。')
            self.lottery_input.delete('1.0','end')
            self.lottery_input.insert('1.0','\n'.join(names))
            self.lottery_input._textbox.edit_modified(False)
            self.update_lottery_counts()
            self.lottery_status.configure(text=f'已导入 {len(names)} 位成员。')
        except Exception as exc:
            messagebox.showerror('导入失败',str(exc),parent=self)

    def clear_lottery_names(self):
        if self.lottery_roll.busy:return
        if not self.lottery_input.get('1.0','end-1c').strip():return
        self.lottery_input.delete('1.0','end')
        self.lottery_input._textbox.edit_modified(False)
        self.update_lottery_counts()
        self.lottery_status.configure(text='已清空名单输入。')

    def on_wheel_exclude_changed(self):
        self.wheel_highlight=None
        self.update_lottery_counts()
        self.refresh_lottery_stage()

    def clear_wheel_rows(self):
        if self.lottery_roll.busy:return
        for rec in self.wheel_rows:rec['frame'].destroy()
        self.wheel_rows.clear()
        self.add_wheel_row('选项 1','10',refresh=False)
        self.wheel_highlight=None
        self.update_lottery_counts()
        self.refresh_lottery_stage()
        self.lottery_status.configure(text='已重置轮盘选项。')

    def open_wheel_batch_dialog(self):
        if self.lottery_roll.busy:return
        win=ctk.CTkToplevel(self)
        win.title('批量导入轮盘选项');win.resizable(False,False)
        self.configure_toplevel(win,440,360,modal=True)
        self.label(win,'每行一项，支持“名称 比例”（无比例则默认 10）：',size=12,color=MUTED).pack(anchor='w',padx=20,pady=(16,8))
        t=theme.current()
        box=ctk.CTkTextbox(win,height=190,fg_color=t['panel'],text_color=t['fg'],corner_radius=12,font=('Microsoft YaHei UI',13),wrap='word')
        box.pack(fill='both',expand=True,padx=20,pady=(0,12))
        box.insert('1.0','一等奖 10\n二等奖 20\n三等奖 30\n参与奖 40')
        bar=ctk.CTkFrame(win,fg_color='transparent');bar.pack(fill='x',padx=20,pady=(0,16))
        def apply_batch(replace=True):
            items=parse_wheel_text(box.get('1.0','end-1c'))
            if not items:
                messagebox.showinfo('提示','请至少输入一个有效选项。',parent=win);return
            if replace:
                for rec in self.wheel_rows:rec['frame'].destroy()
                self.wheel_rows.clear()
            for name,weight in items:
                self.add_wheel_row(name,weight,refresh=False)
            self.wheel_highlight=None
            self.update_lottery_counts()
            self.refresh_lottery_stage()
            self.lottery_status.configure(text=f'已导入 {len(items)} 个轮盘选项。')
            win.destroy()
        self.button(bar,'替换现有选项',lambda:apply_batch(True),True).pack(side='left',padx=(0,8))
        self.button(bar,'追加到末尾',lambda:apply_batch(False)).pack(side='left')
        self.button(bar,'取消',win.destroy).pack(side='right')

    def render_lottery_presets(self):
        if not hasattr(self,'lottery_preset_bar'):return
        for child in self.lottery_preset_bar.winfo_children():
            child.destroy()
        self.lottery_preset_buttons=[]
        for i,item in enumerate(self.lottery_presets):
            done=item['drawn']>=item['count']
            prefix='✓ ' if done else ''
            label=f'{prefix}{item["name"]}  {item["drawn"]}/{item["count"]}'
            active=(i==self.active_preset_index)
            btn=self.button(self.lottery_preset_bar,label,lambda idx=i:self.select_lottery_preset(idx),active)
            btn.configure(height=34,corner_radius=17,font=('Microsoft YaHei UI',12))
            if not active and done:
                btn.configure(text_color=theme.current()['muted'],fg_color=theme.current()['panel'])
            btn.pack(side='left')
            self.lottery_preset_buttons.append(btn)
        self.lottery_preset_bar._flow_signature=None
        self.lottery_preset_bar.queue_reflow()
        self.after(60,self.queue_layout)

    def select_lottery_preset(self,index,silent=False):
        if self.lottery_roll.busy or not (0<=index<len(self.lottery_presets)):return
        self.active_preset_index=index
        item=self.lottery_presets[index]
        self._syncing_preset=True
        try:
            self.lottery_prize_var.set(item['name'])
            remaining=item['count']-item['drawn']
            target_count=remaining if remaining>0 else item['count']
            self.lottery_number_var.set(str(target_count))
        finally:
            self._syncing_preset=False
        for m in (self.lottery,self.number_lottery,self.wheel_lottery):
            self.lottery_stage_pending[m]=True
        self.lottery_stage_error=None
        self.wheel_highlight=None
        self.lottery_stage.stop_party()
        self.wheel_stage.stop_party()
        big=self.lottery_stage_window is not None and self.lottery_stage_window.winfo_exists()
        if big:
            self.lottery_big_stage.stop_party()
            self.wheel_big_stage.stop_party()
        self.render_lottery_presets()
        if not silent and hasattr(self,'lottery_status'):
            if remaining>0:
                self.lottery_status.configure(text=f'已切换至 {item["name"]}（剩余 {remaining}/{item["count"]} 名）。')
            else:
                self.lottery_status.configure(text=f'{item["name"]} 已抽满 {item["drawn"]}/{item["count"]} 名，仍可继续加抽。')
        self.refresh_lottery_stage()
        if big:
            active_stage=self.wheel_big_stage if self.active_lottery() is self.wheel_lottery else self.lottery_big_stage
            self.lottery_stage_window.after_idle(active_stage.focus_set)

    def record_preset_draw(self,prize_name,count):
        target_idx=None
        if self.active_preset_index is not None and 0<=self.active_preset_index<len(self.lottery_presets):
            if self.lottery_presets[self.active_preset_index]['name']==prize_name:
                target_idx=self.active_preset_index
        if target_idx is None:
            for i,item in enumerate(self.lottery_presets):
                if item['name']==prize_name:
                    target_idx=i;break
        if target_idx is None:return
        item=self.lottery_presets[target_idx]
        item['drawn']+=count
        remaining=item['count']-item['drawn']
        if remaining>0 and self.active_preset_index==target_idx:
            self._syncing_preset=True
            try:self.lottery_number_var.set(str(remaining))
            finally:self._syncing_preset=False
        self.render_lottery_presets()

    def next_lottery_preset(self):
        if self.lottery_roll.busy or not self.lottery_presets:return
        total=len(self.lottery_presets)
        start=0 if self.active_preset_index is None else (self.active_preset_index+1)%total
        # Prefer the next unfinished preset if one exists.
        chosen=start
        for offset in range(total):
            idx=(start+offset)%total
            if self.lottery_presets[idx]['drawn']<self.lottery_presets[idx]['count']:
                chosen=idx;break
        self.select_lottery_preset(chosen)

    def open_preset_dialog(self):
        if self.lottery_roll.busy:return
        win=ctk.CTkToplevel(self)
        win.title('管理奖项流程');win.resizable(False,False)
        self.configure_toplevel(win,540,420,modal=True)
        self.label(win,'配置奖项名称、计划人数与抽奖顺序，主界面可直接点选并自动记录已抽进度。',size=12,color=MUTED,wraplength=490).pack(anchor='w',padx=20,pady=(16,10))
        t=theme.current()
        list_frame=ctk.CTkScrollableFrame(win,fg_color=t['panel'],corner_radius=12,height=240)
        list_frame.pack(fill='both',expand=True,padx=20,pady=(0,12))
        rows=[]

        def refresh_order_buttons():
            for i,r in enumerate(rows):
                r['up_btn'].configure(state='normal' if i>0 else 'disabled')
                r['down_btn'].configure(state='normal' if i<len(rows)-1 else 'disabled')
                r['del_btn'].configure(state='normal' if len(rows)>1 else 'disabled')

        def repack_rows():
            for r in rows:r['frame'].pack_forget()
            for r in rows:r['frame'].pack(fill='x',padx=8,pady=4)
            refresh_order_buttons()

        def move_row(rec,delta):
            idx=rows.index(rec)
            nxt=idx+delta
            if 0<=nxt<len(rows):
                rows[idx],rows[nxt]=rows[nxt],rows[idx]
                repack_rows()

        def delete_row(rec):
            if len(rows)<=1:return
            rows.remove(rec)
            rec['frame'].destroy()
            refresh_order_buttons()

        def step_count(var,delta):
            try:val=int(var.get().strip())
            except ValueError:val=1
            var.set(str(max(1,min(10000,val+delta))))

        def add_row(name='新奖项',count=1,drawn=0):
            frame=ctk.CTkFrame(list_frame,fg_color='transparent')
            name_var=StringVar(value=name)
            count_var=StringVar(value=str(count))
            name_entry=ctk.CTkEntry(frame,textvariable=name_var,height=34,fg_color=t['bg'],text_color=t['fg'],placeholder_text_color=t['muted'],border_color=t['border'],
                font=('Microsoft YaHei UI',13),placeholder_text='奖项名称')
            name_entry.pack(side='left',fill='x',expand=True,padx=(0,8))
            minus_btn=self.button(frame,'−',lambda v=count_var:step_count(v,-1))
            minus_btn.configure(width=30,height=32);minus_btn.pack(side='left',padx=(0,3))
            count_entry=ctk.CTkEntry(frame,textvariable=count_var,width=56,height=34,fg_color=t['bg'],text_color=t['fg'],border_color=t['border'],
                font=('Microsoft YaHei UI',13),justify='center')
            count_entry.pack(side='left',padx=(0,3))
            plus_btn=self.button(frame,'＋',lambda v=count_var:step_count(v,1))
            plus_btn.configure(width=30,height=32);plus_btn.pack(side='left',padx=(0,8))
            drawn_label=self.label(frame,f'已抽 {drawn}',size=11,color=MUTED)
            drawn_label.configure(width=48,anchor='center');drawn_label.pack(side='left',padx=(0,6))
            rec={'frame':frame,'name_var':name_var,'count_var':count_var,'drawn':drawn,'drawn_label':drawn_label}
            up_btn=self.button(frame,'↑',lambda r=rec:move_row(r,-1))
            up_btn.configure(width=28,height=30,fg_color='transparent');up_btn.pack(side='left',padx=1)
            down_btn=self.button(frame,'↓',lambda r=rec:move_row(r,1))
            down_btn.configure(width=28,height=30,fg_color='transparent');down_btn.pack(side='left',padx=1)
            del_btn=self.button(frame,'×',lambda r=rec:delete_row(r))
            del_btn.configure(width=28,height=30,fg_color='transparent');del_btn.pack(side='left',padx=(2,0))
            rec.update({'up_btn':up_btn,'down_btn':down_btn,'del_btn':del_btn})
            rows.append(rec)
            repack_rows()

        for item in self.lottery_presets:
            add_row(item['name'],item['count'],item['drawn'])

        bar=ctk.CTkFrame(win,fg_color='transparent');bar.pack(fill='x',padx=20,pady=(0,16))

        def reset_progress():
            for r in rows:
                r['drawn']=0
                r['drawn_label'].configure(text='已抽 0')

        def save_presets():
            cleaned=[]
            for r in rows:
                name=r['name_var'].get().strip()
                if not name:
                    messagebox.showinfo('提示','奖项名称不能为空。',parent=win);return
                try:
                    n=int(r['count_var'].get().strip())
                    if not 1<=n<=10000:raise ValueError
                except ValueError:
                    messagebox.showinfo('提示',f'“{name}”的计划人数须为 1–10000 的整数。',parent=win);return
                cleaned.append({'name':name,'count':n,'drawn':r['drawn']})
            self.lottery_presets=cleaned
            idx=min(self.active_preset_index or 0,len(cleaned)-1)
            self.select_lottery_preset(idx,silent=True)
            self.lottery_status.configure(text=f'已保存 {len(cleaned)} 个奖项配置。')
            win.destroy()

        self.button(bar,'＋ 添加奖项',lambda:add_row('新奖项',1,0)).pack(side='left',padx=(0,8))
        self.button(bar,'重置进度',reset_progress).pack(side='left')
        self.button(bar,'取消',win.destroy).pack(side='right')
        self.button(bar,'保存',save_presets,True).pack(side='right',padx=(0,8))

    def reset_default_wheel(self):
        if self.lottery_roll.busy:return
        self.wheel_equal_check.deselect()
        self.wheel_exclude.deselect()
        for rec in self.wheel_rows:rec['frame'].destroy()
        self.wheel_rows.clear()
        for item_name,item_weight in [('一等奖','10'),('二等奖','20'),('三等奖','30'),('谢谢参与','40')]:
            self.add_wheel_row(item_name,item_weight,refresh=False)
        self.wheel_highlight=None
        self.update_lottery_counts()
        self.refresh_lottery_stage()

    def ensure_wheel_rows(self):
        if getattr(self,'_wheel_rows_built',False):return
        self._wheel_rows_built=True
        if not self.wheel_rows:
            for item_name,item_weight in [('一等奖','10'),('二等奖','20'),('三等奖','30'),('谢谢参与','40')]:
                self.add_wheel_row(item_name,item_weight,refresh=False)

    def collect_wheel_items(self):
        self.ensure_wheel_rows()
        equal=bool(self.wheel_equal_check.get())
        return [(rec['name_var'].get(),'1' if equal else rec['weight_var'].get()) for rec in self.wheel_rows]

    def set_wheel_locked(self,locked):
        state='disabled' if locked else 'normal'
        equal=bool(self.wheel_equal_check.get())
        for btn in (self.wheel_add_button,self.wheel_batch_button,self.wheel_clear_button,
                    self.wheel_default_button,self.wheel_equal_check,self.wheel_exclude):
            btn.configure(state=state)
        for rec in self.wheel_rows:
            rec['name_entry'].configure(state=state)
            rec['weight_entry'].configure(state='disabled' if (locked or equal) else 'normal')
            rec['remove_btn'].configure(state=state)

    def queue_wheel_update(self):
        if getattr(self,'_wheel_syncing',False):return
        if self.lottery_count_job is not None:self.after_cancel(self.lottery_count_job)
        self.lottery_count_job=self.after(120,self._apply_wheel_edit)

    def _apply_wheel_edit(self):
        self.lottery_count_job=None
        self.wheel_highlight=None
        self.update_lottery_counts()
        self.refresh_lottery_stage()

    def select_lottery_mode(self,mode):
        if self.lottery_roll.busy:return
        self.lottery_mode.set(mode)
        self.lottery_names_area.pack_forget();self.lottery_numbers_area.pack_forget();self.lottery_wheel_area.pack_forget()
        self.lottery_stage.pack_forget();self.wheel_stage.pack_forget()
        if mode=='数字抽奖':
            self.lottery_numbers_area.pack(fill='x')
            self.lottery_options_row.pack(fill='x',pady=(0,10),after=self.lottery_counts)
            self.lottery_stage.pack(fill='x',pady=(0,12),before=self.lottery_run_button.master)
        elif mode=='轮盘抽奖':
            self.ensure_wheel_rows()
            self.lottery_wheel_area.pack(fill='x')
            self.lottery_options_row.pack_forget()
            self.wheel_stage.pack(fill='x',pady=(0,12),before=self.lottery_run_button.master)
        else:
            self.lottery_names_area.pack(fill='x')
            self.lottery_options_row.pack(fill='x',pady=(0,10),after=self.lottery_counts)
            self.lottery_stage.pack(fill='x',pady=(0,12),before=self.lottery_run_button.master)
        self.lottery_stage_error=None
        self.update_lottery_counts(refresh_stage=False)
        self.show_lottery_result()
        self.after_idle(self.refresh_lottery_stage)
        self.after(80,self.queue_layout)

    def lottery_bounds(self):
        try:
            start_val=self.lottery_bound_vars[0].get() if hasattr(self,'lottery_bound_vars') and len(self.lottery_bound_vars)>=2 else self.lottery_start.get()
            end_val=self.lottery_bound_vars[1].get() if hasattr(self,'lottery_bound_vars') and len(self.lottery_bound_vars)>=2 else self.lottery_end.get()
            return int(start_val),int(end_val)
        except ValueError:raise ValueError('起始号和结束号必须是整数。') from None

    def active_lottery_copy_values(self):
        if self.lottery_result_view.get()=='全部记录':
            return [f'第 {r["round"]} 轮 · {r["time"]} · {r["mode"]} · {r["event"]} / {r["prize"]}：' + '、'.join(r['winners'])
                    for r in self.lottery_all_history]
        model=self.active_lottery()
        if model is self.wheel_lottery:
            return list(model.history)
        return [self.format_lottery_value(v,model) for v in model.winners]

    def show_lottery_result(self):
        model=self.active_lottery()
        if self.lottery_result_view.get()=='全部记录':
            lines=[f'[{r["time"]}] 第 {r["round"]} 轮（{r["mode"]} · {r["prize"]}）：' + '、'.join(r['winners'])
                   for r in self.lottery_all_history]
            self.set_result(self.lottery_output,'\n'.join(lines))
        elif model is self.wheel_lottery:
            self.set_result(self.lottery_output,'\n'.join(f'第 {index} 轮：{value}' for index,value in enumerate(model.history,1)))
            self.lottery_status.configure(text=f'第 {model.rounds} 轮 · 抽中：{model.winners[0]}' if model.rounds else '准备就绪。')
        else:
            self.set_result(self.lottery_output,'\n'.join(f'{index}. {self.format_lottery_value(value,model)}' for index,value in enumerate(model.winners,1)))
            unit='个号码' if model is self.number_lottery else '人'
            self.lottery_status.configure(text=f'第 {model.rounds} 轮 · 已抽出 {len(model.winners)} {unit}' if model.rounds else '准备就绪。')
        self.lottery_copy.configure(state='normal' if self.active_lottery_copy_values() else 'disabled')
        self.lottery_export_button.configure(state='normal' if self.lottery_all_history else 'disabled')
        self.refresh_lottery_stage()

    def lottery_names_modified(self,event=None):
        if not self.lottery_input._textbox.edit_modified():return
        self.lottery_input._textbox.edit_modified(False)
        if self.lottery_count_job is not None:self.after_cancel(self.lottery_count_job)
        self.lottery_count_job=self.after(150,self.update_lottery_counts)

    def update_lottery_counts(self,refresh_stage=True):
        if self.lottery_count_job is not None:
            self.after_cancel(self.lottery_count_job);self.lottery_count_job=None
        self.lottery_stage_error=None
        if self.lottery_mode.get()=='轮盘抽奖':
            equal=bool(self.wheel_equal_check.get())
            exclude=bool(self.wheel_exclude.get())
            raw_items=self.collect_wheel_items()
            weights=[]
            valid=True
            for rec in self.wheel_rows:
                name=rec['name_var'].get().strip()
                if exclude and name in self.wheel_lottery.drawn:
                    weights.append(0.0);continue
                try:
                    w=1.0 if equal else float(rec['weight_var'].get())
                    if not (w>0) or w==float('inf'):raise ValueError
                    weights.append(w)
                except ValueError:
                    weights.append(0.0);valid=False
            total=sum(weights)
            for rec,w in zip(self.wheel_rows,weights):
                name=rec['name_var'].get().strip()
                if exclude and name in self.wheel_lottery.drawn:
                    rec['pct_label'].configure(text='已中')
                else:
                    rec['pct_label'].configure(text=f'{w/total*100:.1f}%' if total>0 and w>0 else '—')
            try:
                items=self.wheel_lottery.eligible(raw_items,exclude)
                if not items:
                    text='当前轮盘选项已全部抽完，请重置或关闭排除'
                elif equal:
                    text=f'可抽 {len(items)}/{len(raw_items)} 项 · 均等分配 · 每轮抽取 1 项'
                else:
                    text=f'可抽 {len(items)}/{len(raw_items)} 项 · 总比例 {sum(w for _,w in items):g} · 每轮抽取 1 项'
            except ValueError as exc:
                text=str(exc) if not valid or any(not rec['name_var'].get().strip() for rec in self.wheel_rows) else '请检查轮盘选项'
            self.lottery_counts.configure(text=text)
            if refresh_stage:self.refresh_lottery_stage()
            return
        if self.lottery_mode.get()=='数字抽奖':
            try:
                start,end=self.lottery_bounds()
                available=self.number_lottery.available(start,end,bool(self.lottery_exclude.get()))
                text=f'{start}–{end} 号 · 共 {end-start+1} 个 · 可抽取 {available} 个'
            except ValueError as exc:text=str(exc)
            self.lottery_counts.configure(text=text)
            if refresh_stage:self.refresh_lottery_stage()
            return
        names,duplicates=parse_names(self.lottery_input.get('1.0','end-1c'))
        available=len(self.lottery.eligible(names,bool(self.lottery_exclude.get())))
        text=f'名单 {len(names)} 人 · 可抽取 {available} 人'
        if duplicates:text+=f' · 已合并 {duplicates} 个重复项'
        self.lottery_counts.configure(text=text)
        if refresh_stage:self.refresh_lottery_stage()

    def draw_lottery(self):
        if self.lottery_roll.state=='rolling':self.stop_lottery_roll()
        elif not self.lottery_roll.busy:self.start_lottery_roll()

    def copy_lottery(self):
        if self.lottery_roll.busy:return
        values=self.active_lottery_copy_values()
        if not values:return
        try:
            self.clipboard_clear();self.clipboard_append('\n'.join(map(str,values)))
            self.lottery_status.configure(text='已复制中奖记录。')
        except TclError:self.lottery_status.configure(text='剪贴板暂时不可用，请重试。')

    def export_lottery_history(self):
        if self.lottery_roll.busy or not self.lottery_all_history:return
        path=filedialog.asksaveasfilename(parent=self,title='导出抽奖记录',defaultextension='.csv',
            initialfile='抽奖记录.csv',filetypes=[('CSV 表格','*.csv'),('文本文件','*.txt')])
        if not path:return
        try:
            target=Path(path)
            if target.suffix.lower()=='.csv':
                with target.open('w',encoding='utf-8-sig',newline='') as f:
                    writer=csv.writer(f)
                    writer.writerow(['轮次','时间','模式','活动名称','奖项','中奖结果'])
                    for r in self.lottery_all_history:
                        writer.writerow([r['round'],r['time'],r['mode'],r['event'],r['prize'],'、'.join(r['winners'])])
            else:
                lines=[f'[{r["time"]}] 第 {r["round"]} 轮 | {r["mode"]} | {r["event"]} - {r["prize"]} | ' + '、'.join(r['winners'])
                       for r in self.lottery_all_history]
                target.write_text('\n'.join(lines),encoding='utf-8')
            self.lottery_status.configure(text=f'已导出 {len(self.lottery_all_history)} 轮记录：{target.name}')
        except OSError as exc:
            messagebox.showerror('导出失败',str(exc),parent=self)

    def reset_lottery(self):
        if self.lottery_roll.busy:return
        model=self.active_lottery()
        if model.rounds and not messagebox.askokcancel('重置抽奖','清除当前模式的中奖记录和结果？输入设置将保留，所有项可重新参与。',parent=self):return
        model.reset()
        self.lottery_stage_pending[model]=True
        self.lottery_stage_error=None
        if model is self.wheel_lottery:self.wheel_highlight=None
        for item in self.lottery_presets:item['drawn']=0
        if self.active_preset_index is not None and 0<=self.active_preset_index<len(self.lottery_presets):
            self._syncing_preset=True
            try:self.lottery_number_var.set(str(self.lottery_presets[self.active_preset_index]['count']))
            finally:self._syncing_preset=False
        self.render_lottery_presets()
        self.lottery_round_meta.pop(model,None)
        self.show_lottery_result()
        self.update_lottery_counts()
