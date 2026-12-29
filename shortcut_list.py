"""Virtualized shortcut cards: paint visible rows, not hundreds of live widgets."""
import bisect
import math
import tkinter as tk
from tkinter import font
import customtkinter as ctk
import theme

class ShortcutList(ctk.CTkFrame):
    def __init__(self,parent,on_copy):
        t=theme.current()
        super().__init__(parent,fg_color=t['bg'],corner_radius=0)
        self.on_copy=on_copy
        self.records=[]
        self.offsets=[0]
        self.row_metrics=[]
        self.wheel_remainder=0
        self.job=None
        self.layout_key=None
        self.canvas=tk.Canvas(self,bg=t['bg'],highlightthickness=0,bd=0,takefocus=True)
        self._parent_canvas=self.canvas
        self.scrollbar=ctk.CTkScrollbar(self,command=self.scroll)
        self.scrollbar.pack(side='right',fill='y')
        self.canvas.pack(fill='both',expand=True)
        self.canvas.configure(yscrollcommand=self.scrolled)
        self.canvas.bind('<Configure>',self.schedule)
        self.canvas.bind('<MouseWheel>',self.wheel)
        self.canvas.bind('<Button-1>',self.click)
        self.canvas.bind('<Motion>',self.hover)
        self.canvas.bind('<Down>',lambda e:self.key_scroll(1,'units'))
        self.canvas.bind('<Up>',lambda e:self.key_scroll(-1,'units'))
        self.canvas.bind('<Next>',lambda e:self.key_scroll(1,'pages'))
        self.canvas.bind('<Prior>',lambda e:self.key_scroll(-1,'pages'))
        self.canvas.bind('<Destroy>',self.cancel)

    def cancel(self,event=None):
        if self.job is not None:self.after_cancel(self.job);self.job=None

    def set_records(self,records):
        self.records=list(records)
        self.layout_key=None
        self.canvas.yview_moveto(0)
        self.schedule()

    def schedule(self,event=None):
        if self.job is None:self.job=self.after(24,self.paint)

    def scroll(self,*args):
        self.canvas.yview(*args);self.schedule()

    def scrolled(self,start,end):
        self.scrollbar.set(start,end);self.schedule()

    def wheel(self,event):
        self.wheel_remainder+=event.delta
        steps=int(self.wheel_remainder/40)
        if steps:
            self.wheel_remainder-=steps*40
            self.canvas.yview_scroll(-steps,'units');self.schedule()
        return 'break'

    def key_scroll(self,amount,kind):
        self.scroll('scroll',amount,kind);return 'break'

    def copy_index(self,event):
        for item in self.canvas.find_withtag('current'):
            for tag in self.canvas.gettags(item):
                if tag.startswith('copy:'):return int(tag.split(':')[1])
        return None

    def hover(self,event):
        self.canvas.configure(cursor='hand2' if self.copy_index(event) is not None else '')

    def click(self,event):
        self.canvas.focus_set()
        index=self.copy_index(event)
        if index is not None:self.on_copy(self.records[index]['name'])

    def rounded(self,x1,y1,x2,y2,r,fill,tags=()):
        return self.canvas.create_polygon(x1+r,y1,x2-r,y1,x2,y1,x2,y1+r,x2,y2-r,x2,y2,x2-r,y2,x1+r,y2,x1,y2,x1,y2-r,x1,y1+r,x1,y1,smooth=True,fill=fill,outline='',tags=tags)

    def apply_theme(self):
        t=theme.current()
        self.configure(fg_color=t['bg'])
        self.canvas.configure(bg=t['bg'])
        self.scrollbar.configure(button_color=t['border'],button_hover_color=t['muted'])
        self.layout_key=None
        self.schedule()

    def paint(self):
        self.job=None
        if not self.winfo_exists() or not self.winfo_ismapped():return
        t=theme.current()
        s=self._get_widget_scaling()
        width=self.canvas.winfo_width()
        key=(width,s,len(self.records))
        if key!=self.layout_key:
            self.layout_key=key
            self.title_font=font.Font(family='Microsoft YaHei UI',size=-round(14*s),weight='bold')
            self.key_font=font.Font(family='Microsoft YaHei UI',size=-round(14*s))
            self.note_font=font.Font(family='Microsoft YaHei UI',size=-round(11*s))
            self.offsets=[0]
            self.row_metrics=[]
            top_w=max(60,width-112*s)
            note_w=max(60,width-40*s)
            title_lh=max(16,self.title_font.metrics('linespace'))
            key_lh=max(16,self.key_font.metrics('linespace'))
            note_lh=max(14,self.note_font.metrics('linespace'))
            for record in self.records:
                title_lines=max(1,math.ceil(self.title_font.measure(record['title'])/top_w))
                key_lines=max(1,math.ceil(self.key_font.measure(record['name'])/top_w))
                note=record['category']+' · '+record['note']
                note_lines=max(1,math.ceil(self.note_font.measure(note)/note_w))
                y_title=12*s
                y_key=y_title+title_lines*title_lh+5*s
                y_note=y_key+key_lines*key_lh+6*s
                card_h=y_note+note_lines*note_lh+14*s
                self.row_metrics.append((y_title,y_key,y_note))
                self.offsets.append(self.offsets[-1]+card_h+9*s)
            self.canvas.configure(scrollregion=(0,0,width,max(1,self.offsets[-1])),yscrollincrement=max(1,round(20*s)))
        self.canvas.delete('all')
        top=self.canvas.canvasy(0)
        bottom=top+self.canvas.winfo_height()
        if not self.records:
            self.canvas.create_text(16*s,30*s,text='没有找到相关快捷键，试试更短的关键词或切换分类。',anchor='nw',width=max(60,width-32*s),font=self.key_font,fill=t['muted'])
            return
        first=max(0,bisect.bisect_right(self.offsets,top)-1)
        for index in range(first,len(self.records)):
            y=self.offsets[index]
            if y>bottom:break
            record=self.records[index]
            y_title,y_key,y_note=self.row_metrics[index]
            end=self.offsets[index+1]-9*s
            self.rounded(0,y,width-4*s,end,12*s,t['panel'])
            self.canvas.create_text(16*s,y+y_title,text=record['title'],anchor='nw',width=max(60,width-112*s),font=self.title_font,fill=t['fg'])
            self.canvas.create_text(16*s,y+y_key,text=record['name'],anchor='nw',width=max(60,width-112*s),font=self.key_font,fill=t['accent_text'])
            self.canvas.create_text(16*s,y+y_note,text=record['category']+' · '+record['note'],anchor='nw',width=max(60,width-40*s),font=self.note_font,fill=t['muted'])
            tag=f'copy:{index}'
            self.rounded(width-83*s,y+15*s,width-19*s,y+47*s,9*s,t['pill_bg'],(tag,))
            self.canvas.create_text(width-51*s,y+31*s,text='复制',font=self.note_font,fill=t['fg'],tags=(tag,))
