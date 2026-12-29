"""Shared animated draw controller for the workbench and fullscreen stage."""
import datetime as dt
import math
import time
import tkinter as tk
import customtkinter as ctk
from lottery import RollingDraw,WheelLottery,format_draw_number
from lottery_stage import LotteryStage,WheelStage,THEMES
from responsive import FlowFrame
from styled_controls import ChevronOptionMenu
import theme


class LotteryPresentation:
    def build_lottery_presentation(self,page):
        self.lottery_roll=RollingDraw();self.lottery_roll_job=None;self.lottery_auto_job=None
        self.lottery_stage_window=None;self.lottery_space_down=False;self.lottery_round_meta={}
        self.lottery_stage_pending={self.lottery:True,self.number_lottery:True,self.wheel_lottery:True}
        self.lottery_stage_error=None;self.lottery_stage_refresh_job=None
        self.lottery_all_history=[]
        self.wheel_angle=0.0;self.wheel_highlight=None;self.wheel_items=[]
        self.wheel_stop_start=0.0;self.wheel_stop_end=0.0;self.wheel_target_index=None;self.wheel_target_name=None
        details=FlowFrame(page,fg_color='transparent');details.pack(fill='x',pady=(0,8))
        self.lottery_event=self.entry_group(details,'活动名称','幸运抽奖',150)
        self.lottery_prize=self.entry_group(details,'奖项','三等奖',120)
        self.lottery_event_var=tk.StringVar(value=self.lottery_event.get())
        self.lottery_event_var.trace_add('write',lambda *args:self.queue_lottery_stage_refresh())
        self.lottery_event.configure(textvariable=self.lottery_event_var)
        self.lottery_prize_var=tk.StringVar(value=self.lottery_prize.get())
        self.lottery_prize_var.trace_add('write',self.on_lottery_prize_typed)
        self.lottery_prize.configure(textvariable=self.lottery_prize_var)
        self.lottery_preset_edit=self.button(details,'管理奖项',self.open_preset_dialog)
        self.lottery_preset_edit.configure(height=36,width=88)
        self.lottery_preset_edit.pack(side='left',padx=(8,0))
        self.lottery_preset_bar=FlowFrame(page,fg_color='transparent')
        self.lottery_preset_bar.pack(fill='x',pady=(0,10))
        self.lottery_preset_buttons=[]
        style=FlowFrame(page,fg_color='transparent');style.pack(fill='x',pady=(0,12))
        self.lottery_theme=tk.StringVar(value='简约')
        t=theme.current()
        self.lottery_auto=ChevronOptionMenu(style,values=['手动停止','3 秒后开奖','5 秒后开奖','10 秒后开奖'],
            height=36,width=130)
        self.lottery_auto.pack(side='left')
        self.lottery_sound=ctk.CTkCheckBox(style,text='开奖提示音',text_color=t['fg'],fg_color=t['primary_bg'],hover_color=t['primary_hover'],border_color=t['muted'],checkmark_color=t['primary_fg'],
            font=('Microsoft YaHei UI',12),checkbox_width=18,checkbox_height=18)
        self.lottery_sound.pack(side='left')
        self.lottery_stage=LotteryStage(page)
        self.lottery_stage.pack(fill='x',pady=(0,12))
        self.lottery_stage.bind('<Button-1>',self.lottery_stage_clicked)
        self.wheel_stage=WheelStage(page)
        self.wheel_stage.bind('<Button-1>',self.lottery_stage_clicked)
        self.bind('<KeyPress-space>',self.lottery_space_press,add='+')
        self.bind('<KeyRelease-space>',self.lottery_space_release,add='+')
        self.bind('<FocusOut>',self.lottery_space_release,add='+')
        self.bind('<F11>',self.lottery_full_key,add='+')
        self.bind('<Escape>',self.lottery_escape,add='+')

    def queue_lottery_stage_refresh(self):
        if getattr(self,'_syncing_preset',False):return
        self.lottery_stage_error=None
        if self.lottery_stage_refresh_job is not None:
            self.after_cancel(self.lottery_stage_refresh_job)
        self.lottery_stage_refresh_job=self.after(60,self._run_queued_stage_refresh)

    def _run_queued_stage_refresh(self):
        self.lottery_stage_refresh_job=None
        self.refresh_lottery_stage()

    def on_lottery_prize_typed(self,*args):
        if getattr(self,'_syncing_preset',False):return
        typed=self.lottery_prize_var.get().strip()
        matched=None
        for i,item in enumerate(getattr(self,'lottery_presets',[])):
            if item['name']==typed:
                matched=i;break
        if matched!=getattr(self,'active_preset_index',None):
            self.active_preset_index=matched
            self.render_lottery_presets()
        self.queue_lottery_stage_refresh()

    def lottery_stage_clicked(self,event):
        event.widget.focus_set();self.draw_lottery();return 'break'

    def lottery_space_press(self,event):
        if self.active_builder!='lottery_page':return
        if event.widget.winfo_class() in ('Entry','Text','TEntry','Spinbox'):return
        if not self.lottery_space_down:
            self.lottery_space_down=True;self.draw_lottery()
        return 'break'

    def lottery_space_release(self,event=None):
        self.lottery_space_down=False

    def lottery_full_key(self,event=None):
        if self.active_builder!='lottery_page':return
        if self.lottery_stage_window is not None and self.lottery_stage_window.winfo_exists():
            window=self.lottery_stage_window
            window.attributes('-fullscreen',not bool(window.attributes('-fullscreen')))
        else:self.open_lottery_stage()
        return 'break'

    def lottery_escape(self,event=None):
        if self.active_builder!='lottery_page':return
        if self.lottery_stage_window is not None:self.close_lottery_stage();return 'break'
        if self.lottery_roll.busy:self.cancel_lottery_roll();return 'break'

    def lottery_stage_page(self,delta):
        if self.lottery_stage_window is None or not self.lottery_stage_window.winfo_exists():return
        if self.active_lottery() is self.wheel_lottery or self.lottery_roll.busy:return
        self.lottery_big_stage.change_page(delta)
        return 'break'

    def lock_lottery_settings(self,locked):
        state='disabled' if locked else 'normal'
        for widget in [self.lottery_mode,self.lottery_input,self.lottery_start,self.lottery_end,
                       self.lottery_number,self.lottery_exclude,self.lottery_pad_zero,
                       self.lottery_import_names,self.lottery_clear_names,
                       self.lottery_event,self.lottery_prize,self.lottery_preset_edit,
                       self.lottery_auto,self.lottery_sound,self.lottery_reset_button]:
            widget.configure(state=state)
        for btn in getattr(self,'lottery_preset_buttons',[]):
            btn.configure(state=state)
        self.set_wheel_locked(locked)
        self.lottery_copy.configure(state='disabled' if locked or not self.active_lottery_copy_values() else 'normal')

    def start_lottery_roll(self):
        try:
            model=self.active_lottery()
            if model is self.wheel_lottery:
                items=model.eligible(self.collect_wheel_items(),bool(self.wheel_exclude.get()))
                if not items:raise ValueError('当前轮盘选项已全部抽完，请重置或关闭排除。')
                self.wheel_items=items
                self.wheel_highlight=None
                self.wheel_target_index=None
                self.wheel_target_name=None
                self.lottery_roll.start(model,lambda n:[self.wheel_target_name or items[0][0]],1)
            else:
                count=int(self.lottery_number.get())
                if not 1<=count<=10000:raise ValueError('每轮抽取数量须为 1–10000。')
                exclude=bool(self.lottery_exclude.get())
                if model is self.number_lottery:
                    start,end=self.lottery_bounds()
                    self.lottery_roll_end=end
                    picker=lambda n:model.pick(start,end,n,exclude)
                else:
                    text=self.lottery_input.get('1.0','end-1c')
                    picker=lambda n:model.pick(text,n,exclude)
                self.lottery_roll.start(model,picker,count)
        except ValueError as exc:
            msg='抽取数量必须是正整数。' if 'invalid literal' in str(exc) else str(exc)
            self.lottery_status.configure(text=msg)
            self.lottery_stage_error=msg
            self.refresh_lottery_stage()
            return
        self.lottery_stage_error=None
        self.lottery_current_title=self.lottery_event.get().strip() or '幸运抽奖'
        self.lottery_current_prize=self.lottery_prize.get().strip() or '幸运奖'
        self.lottery_stage.stop_party()
        self.wheel_stage.stop_party()
        if self.lottery_stage_window is not None and self.lottery_stage_window.winfo_exists():
            self.lottery_big_stage.stop_party()
            self.wheel_big_stage.stop_party()
        seconds={'手动停止':0,'3 秒后开奖':3,'5 秒后开奖':5,'10 秒后开奖':10}[self.lottery_auto.get()]
        self.lottery_auto_deadline=time.monotonic()+seconds if seconds else None
        self.lock_lottery_settings(True)
        self.lottery_status.configure(text='滚动中，点击停止或按空格键开奖。')
        if seconds:self.lottery_auto_job=self.after(seconds*1000,self.stop_lottery_roll)
        self.refresh_lottery_stage();self.animate_lottery_roll()

    def animate_lottery_roll(self,step=0):
        self.lottery_roll_job=None
        if not self.lottery_roll.busy:return
        if self.active_lottery() is self.wheel_lottery:
            if self.lottery_roll.state=='rolling':
                self.wheel_angle=(self.wheel_angle+10.5)%360.0
                self.refresh_lottery_stage()
                self.lottery_roll_job=self.after(16,self.animate_lottery_roll)
            elif step<90:
                t=(step+1)/90.0
                ease=1.0-(1.0-t)**3
                self.wheel_angle=self.wheel_stop_start+(self.wheel_stop_end-self.wheel_stop_start)*ease
                self.refresh_lottery_stage()
                self.lottery_roll_job=self.after(16,lambda:self.animate_lottery_roll(step+1))
            else:
                self.wheel_angle=self.wheel_stop_end%360.0
                self.reveal_lottery()
            return
        try:self.lottery_roll.spin()
        except ValueError as exc:
            self.cancel_lottery_roll();self.lottery_status.configure(text=str(exc));return
        self.refresh_lottery_stage()
        if self.lottery_roll.state=='rolling':
            self.lottery_roll_job=self.after(85,self.animate_lottery_roll)
        elif step<5:
            self.lottery_roll_job=self.after(100+step*55,lambda:self.animate_lottery_roll(step+1))
        else:self.reveal_lottery()

    def stop_lottery_roll(self):
        if not self.lottery_roll.stop():return
        if self.lottery_auto_job is not None:self.after_cancel(self.lottery_auto_job);self.lottery_auto_job=None
        if self.lottery_roll_job is not None:self.after_cancel(self.lottery_roll_job);self.lottery_roll_job=None
        if self.active_lottery() is self.wheel_lottery:
            idx,name=self.wheel_lottery.pick(self.wheel_items,False)
            self.wheel_target_index=idx;self.wheel_target_name=name
            total=sum(w for _,w in self.wheel_items)
            cum=sum(w for _,w in self.wheel_items[:idx])*360.0/total
            extent=self.wheel_items[idx][1]*360.0/total
            offset=self.wheel_lottery.random.uniform(0.2,0.8) if len(self.wheel_items)>1 else 0.5
            rel=cum+offset*extent
            target_mod=(90.0-rel)%360.0
            delta=(target_mod-(self.wheel_angle%360.0))%360.0
            self.wheel_stop_start=self.wheel_angle
            self.wheel_stop_end=self.wheel_angle+1080.0+delta
        self.lottery_status.configure(text='正在揭晓…')
        self.refresh_lottery_stage();self.animate_lottery_roll()

    def reveal_lottery(self):
        try:
            if not self.lottery_roll.reveal():return
        except ValueError as exc:
            self.cancel_lottery_roll();self.lottery_status.configure(text=str(exc));return
        model=self.active_lottery()
        self.lottery_stage_pending[model]=False
        self.lottery_stage_error=None
        if model is self.wheel_lottery:self.wheel_highlight=self.wheel_target_index
        self.lottery_round_meta[model]=(self.lottery_current_title,self.lottery_current_prize)
        formatted=[self.format_lottery_value(v,model) for v in model.winners]
        self.lottery_all_history.append({
            'round':model.rounds,
            'time':dt.datetime.now().strftime('%H:%M:%S'),
            'mode':self.lottery_mode.get(),
            'event':self.lottery_current_title,
            'prize':self.lottery_current_prize,
            'winners':formatted,
        })
        self.lock_lottery_settings(False)
        self.record_preset_draw(self.lottery_current_prize,len(model.winners))
        self.update_lottery_counts(refresh_stage=False);self.show_lottery_result()
        if self.lottery_sound.get():self.bell()
        big=self.lottery_stage_window is not None and self.lottery_stage_window.winfo_exists()
        if model is self.wheel_lottery:
            (self.wheel_big_stage if big else self.wheel_stage).celebrate()
        else:
            (self.lottery_big_stage if big else self.lottery_stage).celebrate()

    def cancel_lottery_roll(self):
        if not hasattr(self,'lottery_roll') or not self.lottery_roll.cancel():return
        for name in ('lottery_roll_job','lottery_auto_job'):
            job=getattr(self,name)
            if job is not None:self.after_cancel(job);setattr(self,name,None)
        self.wheel_target_index=None;self.wheel_target_name=None
        self.lock_lottery_settings(False)
        self.show_lottery_result();self.refresh_lottery_stage()
        self.lottery_status.configure(text='本轮已取消，未生成新的中奖记录。')

    def build_lottery_idle_prompt(self,model,prize):
        preset_info=''
        idx=getattr(self,'active_preset_index',None)
        if idx is not None and 0<=idx<len(getattr(self,'lottery_presets',[])):
            item=self.lottery_presets[idx]
            if item['name']==prize:
                preset_info=f'奖项进度 {item["drawn"]}/{item["count"]} 名 · '
        if self.lottery_stage_error:
            return ('无法开始抽奖',self.lottery_stage_error,False),f'{preset_info}{self.lottery_stage_error}'
        try:
            count=int(self.lottery_number.get().strip())
            valid_count=1<=count<=10000
        except ValueError:
            count=0;valid_count=False
        if model is self.number_lottery:
            try:
                start,end=self.lottery_bounds()
                available=self.number_lottery.available(start,end,bool(self.lottery_exclude.get()))
            except ValueError as exc:
                return ('请检查号码范围',str(exc),False),f'{preset_info}{exc}'
            if not valid_count:
                return ('请设置抽取数量','每轮抽取数量须为 1–10000 的整数',False),f'{preset_info}等待设置抽取数量'
            if available<=0:
                return ('号码已全部抽完','请点击重置抽奖或关闭“排除之前已中奖项”',False),f'{preset_info}当前可抽取 0 个号码'
            if count>available:
                return (f'准备抽取 {count} 个号码',f'当前仅剩 {available} 个可抽号码（范围 {start}–{end}）',False),f'{preset_info}可抽号码不足，请调整抽取数量'
            return (f'准备抽取 {count} 个号码',f'范围 {start}–{end} 号 · 可抽取 {available} 个 · 点击舞台或按空格开始',True),f'{preset_info}范围 {start}–{end} 号 · 按空格开始抽奖'
        # Name lottery
        from lottery import parse_names
        names,_=parse_names(self.lottery_input.get('1.0','end-1c'))
        available=len(self.lottery.eligible(names,bool(self.lottery_exclude.get())))
        if not names:
            return ('请先输入或导入名单','在上方输入成员名单（每行一位）或点击“导入名单”',False),f'{preset_info}名单 0 人 · 等待导入名单'
        if not valid_count:
            return ('请设置抽取数量','每轮抽取数量须为 1–10000 的整数',False),f'{preset_info}等待设置抽取数量'
        if available<=0:
            return ('名单已全部抽完','请点击重置抽奖或关闭“排除之前已中奖项”',False),f'{preset_info}当前可抽取 0 人'
        if count>available:
            return (f'准备抽取 {count} 人',f'当前仅剩 {available} 人可抽（名单共 {len(names)} 人）',False),f'{preset_info}可抽人数不足，请调整抽取数量'
        return (f'准备抽取 {count} 人',f'名单 {len(names)} 人 · 可抽取 {available} 人 · 点击舞台或按空格开始',True),f'{preset_info}可抽取 {available} 人 · 按空格开始抽奖'

    def refresh_lottery_stage(self):
        if not hasattr(self,'lottery_run_button'):return
        model=self.active_lottery();roll=self.lottery_roll
        is_wheel=model is self.wheel_lottery
        idle_prompt=None
        pending=self.lottery_stage_pending.get(model,not bool(model.winners))
        if roll.busy:
            title,prize=self.lottery_current_title,self.lottery_current_prize
            values=roll.values;state=roll.state
            detail='正在揭晓…' if state=='revealing' else '滚动中 · 点击停止或按空格键开奖'
            if state=='rolling' and self.lottery_auto_deadline is not None:
                detail=f'滚动中 · {max(0,math.ceil(self.lottery_auto_deadline-time.monotonic()))} 秒后开奖'
        else:
            title=self.lottery_event.get().strip() or '幸运抽奖'
            prize=self.lottery_prize.get().strip() or '幸运奖'
            show_winners=(bool(model.winners) and not pending)
            values=model.winners if show_winners else []
            state='finished' if show_winners else 'idle'
            if is_wheel:
                if self.lottery_stage_error:
                    detail=self.lottery_stage_error
                elif show_winners:
                    detail=f'第 {model.rounds} 轮抽中：{values[0]} · 空格开始下一轮'
                else:
                    try:
                        avail_items=self.wheel_lottery.eligible(self.collect_wheel_items(),bool(self.wheel_exclude.get()))
                        detail=f'共 {len(avail_items)} 个可抽选项 · 点击轮盘或按空格开始抽奖' if avail_items else '当前轮盘选项已全部抽完，请重置或关闭排除'
                    except ValueError as exc:
                        detail=str(exc)
            elif show_winners:
                detail=self.lottery_stage_error or f'第 {model.rounds} 轮中奖结果 · 空格开始下一轮'
            else:
                idle_prompt,detail=self.build_lottery_idle_prompt(model,prize)
        big=self.lottery_stage_window is not None and self.lottery_stage_window.winfo_exists()
        if is_wheel:
            try:items=self.wheel_items if roll.busy else self.wheel_lottery.eligible(self.collect_wheel_items(),bool(self.wheel_exclude.get()))
            except ValueError:items=[]
            wargs=(title,prize,items,state,detail,self.wheel_angle,self.wheel_highlight)
            if big:self.wheel_big_stage.set_display(*wargs)
            else:self.wheel_stage.set_display(*wargs)
        else:
            display_values=[self.format_lottery_value(v,model) for v in values]
            args=(title,prize,display_values,state,detail,self.lottery_theme.get(),idle_prompt)
            if big:self.lottery_big_stage.set_display(*args)
            else:self.lottery_stage.set_display(*args)
        btn_title='停止并开奖' if roll.state=='rolling' else '正在揭晓…' if roll.state=='revealing' else '开始下一轮' if (model.winners and not pending) else '开始抽奖'
        btn_state='disabled' if roll.state=='revealing' else 'normal'
        if self.lottery_run_button.cget('text')!=btn_title or self.lottery_run_button.cget('state')!=btn_state:
            self.lottery_run_button.configure(text=btn_title,state=btn_state)
        if big:
            theme_key=theme.current_name()
            if self.lottery_window_theme!=theme_key:
                self.lottery_window_theme=theme_key
                t=theme.current()
                self.lottery_stage_window.configure(fg_color=t['bg'])
                self.lottery_big_controls.configure(fg_color=t['bg'])
                self.lottery_big_run.configure(fg_color=t['primary_bg'],text_color=t['primary_fg'],hover_color=t['primary_hover'])
                self.lottery_big_hint.configure(text_color=t['muted'])
            if self.lottery_big_run.cget('text')!=btn_title or self.lottery_big_run.cget('state')!=btn_state:
                self.lottery_big_run.configure(text=btn_title,state=btn_state)
            copy_state='normal' if model.winners and not roll.busy else 'disabled'
            if self.lottery_big_copy.cget('state')!=copy_state:self.lottery_big_copy.configure(state=copy_state)
            if hasattr(self,'lottery_big_next_prize'):
                np_state='normal' if (not roll.busy and self.lottery_presets) else 'disabled'
                if self.lottery_big_next_prize.cget('state')!=np_state:self.lottery_big_next_prize.configure(state=np_state)
            page_state='normal' if (not is_wheel and not roll.busy and len(values)>12) else 'disabled'
            for button in self.lottery_page_buttons:
                if button.cget('state')!=page_state:button.configure(state=page_state)

    def open_lottery_stage(self):
        if self.lottery_stage_window is not None and self.lottery_stage_window.winfo_exists():
            self.lottery_stage_window.lift();return
        window=ctk.CTkToplevel(self);self.lottery_stage_window=window
        self.lottery_window_theme=None
        window.title('抽奖舞台');window.minsize(480,360)
        self.configure_toplevel(window,1100,760)
        window.protocol('WM_DELETE_WINDOW',self.close_lottery_stage)
        self.lottery_big_stage=LotteryStage(window)
        self.lottery_big_stage.bind('<Button-1>',self.lottery_stage_clicked)
        self.wheel_big_stage=WheelStage(window)
        self.wheel_big_stage.bind('<Button-1>',self.lottery_stage_clicked)
        if self.active_lottery() is self.wheel_lottery:
            self.wheel_big_stage.pack(fill='both',expand=True,padx=12,pady=(8,0))
        else:
            self.lottery_big_stage.pack(fill='both',expand=True,padx=12,pady=(8,0))
        t=theme.current()
        controls=FlowFrame(window,fg_color=t['bg']);self.lottery_big_controls=controls
        controls.pack(fill='x',padx=20,pady=(8,10))
        self.lottery_big_run=self.button(controls,'开始抽奖',self.draw_lottery,True)
        self.lottery_big_run.pack(side='left')
        self.lottery_big_next_prize=self.button(controls,'下一奖项 →',self.next_lottery_preset)
        self.lottery_big_next_prize.pack(side='left')
        self.lottery_big_copy=self.button(controls,'复制结果',self.copy_lottery);self.lottery_big_copy.pack(side='left')
        self.lottery_page_buttons=[]
        for text,direction in [('上一页',-1),('下一页',1)]:
            button=self.button(controls,text,lambda d=direction:self.lottery_big_stage.change_page(d))
            button.configure(width=80);button.pack(side='left');self.lottery_page_buttons.append(button)
        self.button(controls,'返回设置 · Esc',self.close_lottery_stage).pack(side='left')
        self.lottery_big_hint=ctk.CTkLabel(window,text='空格 开始 / 停止    ·    ← / → 翻页    ·    F11 切换全屏    ·    Esc 返回设置',text_color=t['muted'],font=('Microsoft YaHei UI',12))
        self.lottery_big_hint.pack(pady=(0,12))
        window.bind('<KeyPress-space>',self.lottery_space_press)
        window.bind('<KeyRelease-space>',self.lottery_space_release)
        window.bind('<Left>',lambda e:self.lottery_stage_page(-1))
        window.bind('<Right>',lambda e:self.lottery_stage_page(1))
        window.bind('<F11>',self.lottery_full_key);window.bind('<Escape>',self.lottery_escape)
        window.bind('<FocusOut>',self.lottery_space_release,add='+')
        active_stage=self.wheel_big_stage if self.active_lottery() is self.wheel_lottery else self.lottery_big_stage
        window.attributes('-fullscreen',True)
        window.after_idle(active_stage.focus_set)
        window.after_idle(self.refresh_lottery_stage)
        self.lottery_space_down=False;self.refresh_lottery_stage()

    def close_lottery_stage(self):
        window=self.lottery_stage_window;self.lottery_stage_window=None;self.lottery_space_down=False
        if window is not None and window.winfo_exists():window.destroy()
        self.refresh_lottery_stage()
