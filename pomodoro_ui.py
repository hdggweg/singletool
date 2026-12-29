import customtkinter as ctk
from tkinter import messagebox
from responsive import FlowFrame
from pomodoro import Pomodoro
from timing import duration_text
import theme

BG,PANEL,FG,MUTED='#ffffff','#f7f7f8','#202123','#77797e'

class PomodoroTools:
    def pomodoro_page(self,page):
        t=theme.current()
        self.heading(page,'番茄钟','设置专注、短休息和长休息时长。')
        self.pomo=Pomodoro();self.pomo_notice=None
        card=ctk.CTkFrame(page,fg_color=t['panel'],corner_radius=22);card.pack(fill='x',pady=(0,16))
        self.pomo_stage=self.label(card,'专注',size=14,color='#e07a6d' if t['appearance']=='dark' else '#b14a3d');self.pomo_stage.pack(pady=(18,4))
        self.pomo_display=self.label(card,'00:25:00',size=46,bold=True);self.pomo_display.pack(pady=(0,6))
        self.pomo_stats=self.label(card,'本次已完成 0 个番茄 · 专注 0 分钟',size=12,color=MUTED);self.pomo_stats.pack(pady=(0,12))
        self.pomo_progress=ctk.CTkProgressBar(card,height=5,progress_color='#c66556',fg_color=t['progress_bg'])
        self.pomo_progress.pack(fill='x',padx=28,pady=(0,20));self.pomo_progress.set(0)
        fields=FlowFrame(page,fg_color='transparent');fields.pack(fill='x',pady=(0,10))
        self.pomo_fields=[self.entry_group(fields,title,value,52) for title,value in [('专注/分','25'),('短休/分','5'),('长休/分','15'),('每几轮长休','4')]]
        controls=FlowFrame(page,fg_color='transparent');controls.pack(fill='x',pady=(0,8))
        self.pomo_toggle=self.button(controls,'开始专注',self.toggle_pomodoro,True);self.pomo_toggle.pack(side='left')
        self.button(controls,'跳过当前阶段',self.skip_pomodoro).pack(side='left')
        self.button(controls,'重置',self.reset_pomodoro).pack(side='left')
        self.pomo_auto=ctk.CTkCheckBox(page,text='自动开始下一阶段',font=('Microsoft YaHei UI',12),text_color=t['fg'],fg_color=t['primary_bg'],hover_color=t['primary_hover'],border_color=t['muted'],checkmark_color=t['primary_fg'],checkbox_width=18,checkbox_height=18)
        self.pomo_auto.pack(anchor='w',pady=(4,10))
        self.pomo_status=self.label(page,'设置时长后点击开始。默认完成 4 次专注后进入长休息。',size=12,color='#4e655d',wraplength=740);self.pomo_status.pack(anchor='w',pady=(0,8))
        self.label(page,'切换页面或最小化后继续计时，到时提示音及提醒窗。关闭软件后不保留计时与统计。\n睡眠时无法提醒，唤醒后只结算当前阶段，不追补多个番茄。',size=11,color=MUTED,wraplength=740).pack(anchor='w')
        self.pomodoro_tick()

    def setup_pomodoro(self):
        if self.pomo.stage=='专注' and not self.pomo.phase_started and not self.pomo.completed:
            try:
                focus,short,long,rounds=(int(entry.get().strip()) for entry in self.pomo_fields)
            except ValueError:
                raise ValueError('请输入有效的整数分钟和轮数') from None
            if any(not 1<=n<=180 for n in (focus,short,long)) or not 1<=rounds<=12:raise ValueError('专注与休息为 1–180 分钟，长休息间隔为 1–12 轮')
            self.pomo.configure(focus*60,short*60,long*60,rounds)

    def toggle_pomodoro(self):
        try:
            ended=self.pomo.poll(bool(self.pomo_auto.get()))
            if ended:self.pomodoro_finished(ended);self.render_pomodoro();return
            if self.pomo.running:
                ended=self.pomo.pause(bool(self.pomo_auto.get()))
                if ended:self.pomodoro_finished(ended)
                else:self.pomo_status.configure(text='已暂停，可继续或重置后修改设置。')
            else:
                self.setup_pomodoro();self.pomo.start();self.pomo_status.configure(text=f'{self.pomo.stage}进行中…')
            self.render_pomodoro()
        except ValueError as exc:self.pomo_status.configure(text='请检查设置：'+str(exc))

    def skip_pomodoro(self):
        if not messagebox.askokcancel('跳过当前阶段',f'跳过{self.pomo.stage}？跳过专注不会增加已完成番茄数。',parent=self):return
        ended=self.pomo.poll(bool(self.pomo_auto.get()))
        if ended:self.pomodoro_finished(ended)
        else:self.pomo.skip(bool(self.pomo_auto.get()));self.pomo_status.configure(text=f'已跳过，下一阶段：{self.pomo.stage}')
        self.render_pomodoro()

    def reset_pomodoro(self):
        if (self.pomo.phase_started or self.pomo.completed or self.pomo.focus_credit) and not messagebox.askokcancel('重置番茄钟','清除本次计时和统计，重新开始？',parent=self):return
        self.pomo.reset()
        if self.pomo_notice is not None and self.pomo_notice.winfo_exists():self.pomo_notice.destroy()
        for entry in self.pomo_fields:entry.configure(state='normal')
        try:self.setup_pomodoro()
        except ValueError:pass
        self.pomo_status.configure(text='已重置。可修改设置后重新开始。');self.render_pomodoro()

    def render_pomodoro(self):
        text=duration_text(self.pomo.remaining)
        if self.pomo_display.cget('text')!=text:self.pomo_display.configure(text=text)
        if self.pomo_stage.cget('text')!=self.pomo.stage:
            t=theme.current()
            focus_color='#e07a6d' if t['appearance']=='dark' else '#b14a3d'
            self.pomo_stage.configure(text=self.pomo.stage,text_color=focus_color if self.pomo.stage=='专注' else t['accent_text'])
        stats=f'本次已完成 {self.pomo.completed} 个番茄 · 累计专注 {int(self.pomo.focused_seconds)//60} 分钟'
        if self.pomo_stats.cget('text')!=stats:self.pomo_stats.configure(text=stats)
        progress=round(max(0,min(1,1-self.pomo.remaining/self.pomo.durations[self.pomo.stage])),3)
        if abs(self.pomo_progress.get()-progress)>.0005:self.pomo_progress.set(progress)
        title='暂停' if self.pomo.running else '继续'+self.pomo.stage if self.pomo.phase_started else '开始'+self.pomo.stage
        if self.pomo_toggle.cget('text')!=title:self.pomo_toggle.configure(text=title)
        state='disabled' if self.pomo.phase_started or self.pomo.completed or self.pomo.stage!='专注' else 'normal'
        for entry in self.pomo_fields:
            if entry.cget('state')!=state:entry.configure(state=state)

    def pomodoro_finished(self,previous):
        text=f'{previous}结束，下一阶段：{self.pomo.stage}。'+('已自动开始。' if self.pomo.running else '点击开始继续。')
        self.pomo_status.configure(text=text);self.bell()
        if self.pomo_notice is None or not self.pomo_notice.winfo_exists():
            window=ctk.CTkToplevel(self);self.pomo_notice=window
            window.title('番茄钟提醒');window.resizable(False,False)
            self.configure_toplevel(window,360,180)
            self.pomo_notice_text=ctk.CTkLabel(window,text=text,wraplength=300,font=('Microsoft YaHei UI',14),text_color=theme.current()['fg'])
            self.pomo_notice_text.pack(fill='both',expand=True,padx=24,pady=18)
            self.button(window,'知道了',window.destroy,True).pack(pady=(0,18))
        else:self.pomo_notice_text.configure(text=text)
        self.pomo_notice.lift()

    def pomodoro_tick(self):
        ended=self.pomo.poll(bool(self.pomo_auto.get()))
        if ended:self.pomodoro_finished(ended)
        if self.pomo_display.winfo_ismapped():self.render_pomodoro()
        self.after(250,self.pomodoro_tick)
