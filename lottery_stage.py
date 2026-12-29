"""Responsive event stage; animation uses canvas items, no external assets."""
import math
import tkinter as tk
from tkinter import font as tkfont
import theme

THEMES={
    '简约':('#ffffff','#f7f7f8','#202123','#202123','#77797e'),
}

def _stage_palette():
    t=theme.current()
    return t['bg'],t['panel'],t['primary_bg'],t['fg'],t['muted'],t['border'],t['primary_fg']


class LotteryStage(tk.Canvas):
    PAGE_SIZE=12

    def __init__(self,parent,**kwargs):
        super().__init__(parent,background=theme.current()['bg'],highlightthickness=0,height=250,**kwargs)
        self.data=('幸运抽奖','三等奖',[],'idle','点击开始或按空格键抽奖','简约',None)
        self.page=0;self.signature=None;self.cards=[];self.party_job=None
        self.layout_job=None
        self.idle_headline_item=None;self.idle_sub_item=None
        self._measure_font=tkfont.Font(family='Microsoft YaHei UI',size=-14,weight='bold')
        self.bind('<Configure>',self.queue_layout)
        self.bind('<Destroy>',self.close)

    def queue_layout(self,event=None):
        if self.layout_job is None:self.layout_job=self.after(32,self.redraw)

    def close(self,event=None):
        for name in ('party_job','layout_job'):
            job=getattr(self,name)
            if job is not None:self.after_cancel(job);setattr(self,name,None)

    def stop_party(self):
        if self.party_job is not None:self.after_cancel(self.party_job);self.party_job=None
        self.itemconfigure('card_surfaces',outline='')

    def set_display(self,title,prize,values,state,detail,theme,idle_prompt=None):
        if state in ('rolling','revealing'):self.page=0
        self.data=(title,prize,list(values),state,detail,theme,idle_prompt)
        self.redraw()

    def change_page(self,delta):
        pages=max(1,math.ceil(len(self.data[2])/self.PAGE_SIZE))
        self.page=(self.page+delta)%pages;self.redraw()

    def apply_theme(self):
        self.signature=None
        self.configure(bg=theme.current()['bg'])
        self.redraw()

    def redraw(self):
        if self.layout_job is not None:self.after_cancel(self.layout_job);self.layout_job=None
        title,prize,values,state,detail,theme_key,idle_prompt=self.data
        w,h=self.winfo_width(),self.winfo_height()
        if w<20 or h<20:return
        bg,surface,accent,fg,muted,border,_=_stage_palette()
        is_idle=(state=='idle' and not values)
        pages=max(1,math.ceil(len(values)/self.PAGE_SIZE));self.page=min(self.page,pages-1)
        visible=values[self.page*self.PAGE_SIZE:(self.page+1)*self.PAGE_SIZE] or ['—']
        count=1 if is_idle else len(visible)
        columns=1 if count==1 else 2 if count<=4 else 3 if count in (5,6,9) else 5 if count==10 and w>=1000 else 4
        rows=math.ceil(count/columns)
        signature=(w,h,theme.current_name(),is_idle,count,columns,rows)
        if signature!=self.signature:
            self.signature=signature;self.delete('layout');self.cards=[]
            self.idle_headline_item=None;self.idle_sub_item=None
            self.configure(bg=bg)
            self.title_item=self.create_text(w/2,22 if h<400 else 45,fill=muted,anchor='center',tags='layout',width=w-36,
                font=('Microsoft YaHei UI',-max(12,min(24,round(h*.035)))))
            self.prize_item=self.create_text(w/2,53 if h<400 else 100,fill=accent,tags='layout',width=w-36,
                font=('Microsoft YaHei UI',-max(18,min(44,round(h*.065))),'bold'))
            top=78 if h<400 else 150;bottom=h-45
            if is_idle:
                x,y=20,top
                cell_w,cell_h=max(40,w-40),max(64,bottom-top)
                r=min(18,cell_h/5,cell_w/8)
                self.create_polygon(x+r,y,x+cell_w-r,y,x+cell_w,y,x+cell_w,y+r,
                    x+cell_w,y+cell_h-r,x+cell_w,y+cell_h,x+cell_w-r,y+cell_h,
                    x+r,y+cell_h,x,y+cell_h,x,y+cell_h-r,x,y+r,x,y,
                    smooth=True,fill=surface,outline=border,width=1,tags=('layout','card_surfaces'))
                head_y=y+cell_h*0.42
                sub_y=y+cell_h*0.68
                head_px=max(18,min(52,round(cell_h*0.24)))
                sub_px=max(12,min(20,round(cell_h*0.10)))
                self.idle_headline_item=self.create_text(w/2,head_y,fill=fg,anchor='center',tags='layout',
                    width=max(40,cell_w-40),font=('Microsoft YaHei UI',-head_px,'bold'))
                self.idle_sub_item=self.create_text(w/2,sub_y,fill=muted,anchor='center',tags='layout',
                    width=max(40,cell_w-48),font=('Microsoft YaHei UI',-sub_px))
            else:
                gap=12;cell_w=(w-40-gap*(columns-1))/columns;cell_h=max(32,(bottom-top-gap*(rows-1))/rows)
                for i in range(len(visible)):
                    x=20+(i%columns)*(cell_w+gap);y=top+(i//columns)*(cell_h+gap)
                    r=min(18,cell_h/5,cell_w/8)
                    self.create_polygon(x+r,y,x+cell_w-r,y,x+cell_w,y,x+cell_w,y+r,
                        x+cell_w,y+cell_h-r,x+cell_w,y+cell_h,x+cell_w-r,y+cell_h,
                        x+r,y+cell_h,x,y+cell_h,x,y+cell_h-r,x,y+r,x,y,
                        smooth=True,fill=surface,outline='',width=1,tags=('layout','card_surfaces'))
                    item=self.create_text(x+cell_w/2,y+cell_h/2,fill=fg,anchor='center',tags='layout',width=max(20,cell_w-18))
                    self.cards.append((item,cell_w,cell_h))
            self.detail_item=self.create_text(w/2,h-22,fill=muted,tags='layout',width=w-28,
                font=('Microsoft YaHei UI',-max(11,min(17,round(h*.026)))))
        for item,text in [(self.title_item,title),(self.prize_item,prize)]:
            font=tkfont.Font(font=self.itemcget(item,'font'))
            if len(text)>80:text=text[:77]+'…'
            if font.measure(text)>w-40:
                while text and font.measure(text+'…')>w-40:text=text[:-1]
                text+='…'
            self.itemconfigure(item,text=text)
        if is_idle:
            headline,subline,ready=(idle_prompt if idle_prompt else ('准备抽奖','点击此处或按空格键开始',True))
            cell_w=max(40,w-40);cell_h=max(64,(h-45)-(78 if h<400 else 150))
            head_px=max(16,min(52,round(cell_h*0.24)))
            self._measure_font.configure(size=-head_px,weight='bold')
            measured=self._measure_font.measure(headline)
            if measured>cell_w-48:
                head_px=max(14,int(head_px*(cell_w-48)/max(1,measured)))
            self.itemconfigure(self.idle_headline_item,text=headline,fill=fg if ready else muted,
                font=('Microsoft YaHei UI',-head_px,'bold'))
            self.itemconfigure(self.idle_sub_item,text=subline)
            self.itemconfigure(self.detail_item,text=detail)
            return
        for value,(item,width,height) in zip(visible,self.cards):
            text=str(value)
            if len(text)>80:text=text[:77]+'…'
            size=max(11,min(130,round(height*.5),int((width-22)/max(1,len(text))*.95)))
            # Character count alone underestimates Chinese text width.
            self._measure_font.configure(size=-size,weight='bold')
            measured=self._measure_font.measure(text)
            if measured>width-22:size=max(10,int(size*(width-22)/measured))
            self._measure_font.configure(size=-size,weight='bold')
            if self._measure_font.measure(text)>width-22 and size==10:
                while text and self._measure_font.measure(text+'…')>width-22:text=text[:-1]
                text+='…'
            self.itemconfigure(item,text=text,font=('Microsoft YaHei UI',-size,'bold'))
        page_text=f' · 第 {self.page+1}/{pages} 页 · 共 {len(values)} 项' if pages>1 else ''
        self.itemconfigure(self.detail_item,text=detail+page_text)

    def celebrate(self):
        self.stop_party()
        if not self.winfo_ismapped():return
        # A brief neutral outline replaces the colorful confetti effect.
        def frame(step=0):
            if not self.winfo_ismapped() or step>=14:
                self.stop_party();return
            shade=round(186+(247-186)*step/14)
            self.itemconfigure('card_surfaces',outline=f'#{shade:02x}{shade:02x}{shade:02x}')
            self.party_job=self.after(55,lambda:frame(step+1))
        frame()


SLICE_FILLS=('#ffffff','#f3f4f6','#e9ebef','#f8f8fa')


class WheelStage(tk.Canvas):
    """Minimalist weighted roulette wheel canvas with 12-o'clock pointer."""

    def __init__(self,parent,**kwargs):
        super().__init__(parent,background=theme.current()['bg'],highlightthickness=0,height=320,**kwargs)
        self.data=('幸运抽奖','幸运奖',[],'idle','点击开始或按空格键抽奖',0.0,None)
        self.party_job=None
        self.layout_job=None
        self.signature=None
        self.slices=[]
        self.wheel_geom=None
        self.hover_text=None
        self.title_item=None
        self.prize_item=None
        self.detail_item=None
        self._measure_font=tkfont.Font(family='Microsoft YaHei UI',size=-14,weight='bold')
        self.bind('<Configure>',self.queue_layout)
        self.bind('<Motion>',self.on_motion)
        self.bind('<Leave>',self.on_leave)
        self.bind('<Destroy>',self.close)

    def queue_layout(self,event=None):
        if self.layout_job is None:self.layout_job=self.after(24,self.redraw)

    def close(self,event=None):
        for name in ('party_job','layout_job'):
            job=getattr(self,name)
            if job is not None:self.after_cancel(job);setattr(self,name,None)

    def stop_party(self):
        if self.party_job is not None:self.after_cancel(self.party_job);self.party_job=None
        self.itemconfigure('wheel_ring',outline=theme.current()['primary_bg'],width=2)

    def apply_theme(self):
        self.signature=None
        self.configure(bg=theme.current()['bg'])
        self.redraw()

    def set_display(self,title,prize,items,state,detail,angle=0.0,highlight=None):
        self.data=(title,prize,list(items),state,detail,angle,highlight)
        self.redraw()

    def redraw(self):
        if self.layout_job is not None:self.after_cancel(self.layout_job);self.layout_job=None
        title,prize,items,state,detail,angle,highlight=self.data
        w,h=self.winfo_width(),self.winfo_height()
        if w<20 or h<20:return
        bg,surface,accent,fg,muted,border,win_fg=_stage_palette()
        slice_fills=theme.current()['wheel_slices']
        compact=h<420
        title_px=max(12,min(26,round(h*.035)))
        prize_px=max(18,min(48,round(h*.065)))
        detail_px=max(11,min(18,round(h*.026)))
        top=68 if compact else 128
        bottom=h-38
        d=max(80,min(w-40,bottom-top-14))
        r=d/2
        cx,cy=w/2,top+(bottom-top)/2
        self.wheel_geom=(cx,cy,r)
        signature=(w,h,theme.current_name(),tuple(items),state,highlight)
        if signature!=self.signature:
            self.signature=signature
            self.delete('wheel_all')
            self.slices=[]
            self.configure(bg=bg)
            title_y=18 if compact else 40
            prize_y=46 if compact else 90
            self.title_item=self.create_text(w/2,title_y,text='',fill=muted,anchor='center',tags='wheel_all',
                font=('Microsoft YaHei UI',-title_px))
            self.prize_item=self.create_text(w/2,prize_y,text='',fill=accent,anchor='center',tags='wheel_all',
                font=('Microsoft YaHei UI',-prize_px,'bold'))
            total=sum(weight for _,weight in items) if items else 0
            if not items or total<=0:
                self.create_oval(cx-r,cy-r,cx+r,cy+r,fill=surface,outline=border,width=2,tags='wheel_all')
                self.create_text(cx,cy,text='请添加轮盘选项',fill=muted,font=('Microsoft YaHei UI',-max(13,min(24,round(r*.14)))),tags='wheel_all')
            else:
                cum=0.0
                base_px=max(12,min(56,round(r*.16)))
                for i,(name,weight) in enumerate(items):
                    extent=360.0*weight/total
                    is_win=(state=='finished' and highlight==i)
                    fill=accent if is_win else slice_fills[i%len(slice_fills)]
                    if not is_win and len(items)>1 and i==len(items)-1 and i%len(slice_fills)==0:
                        fill=slice_fills[1]
                    text_color=win_fg if is_win else fg
                    if len(items)==1:
                        arc_id=self.create_oval(cx-r,cy-r,cx+r,cy+r,fill=fill,outline=border,width=1,tags='wheel_all')
                    else:
                        arc_id=self.create_arc(cx-r,cy-r,cx+r,cy+r,start=angle+cum,extent=extent,
                            fill=fill,outline=border,width=1,style=tk.PIESLICE,tags='wheel_all')
                    text_id=None
                    if extent>=8:
                        dist=r*(0.5 if len(items)==1 else 0.62)
                        # Scale text to fit slice width naturally on both small and fullscreen wheels.
                        slice_px=max(11,min(base_px,round(r*math.sin(math.radians(min(extent,80)/2))*.58))) if len(items)>1 else max(16,min(64,round(r*.24)))
                        max_text_w=max(32,r*(0.72 if len(items)==1 else min(0.62,math.sin(math.radians(min(extent,100)/2))*1.25)))
                        label,fit_px=self._fit_slice(name,max_text_w,slice_px)
                        mid=math.radians(angle+cum+extent/2)
                        tx=cx+dist*math.cos(mid);ty=cy-dist*math.sin(mid)
                        text_id=self.create_text(tx,ty,text=label,fill=text_color,anchor='center',tags='wheel_all',
                            font=('Microsoft YaHei UI',-fit_px,'bold'))
                    self.slices.append((arc_id,text_id,cum,extent,len(items)==1))
                    cum+=extent
                self.create_oval(cx-r,cy-r,cx+r,cy+r,outline=accent,width=2,tags=('wheel_all','wheel_ring'))
                hub=max(10,r*0.12)
                self.create_oval(cx-hub,cy-hub,cx+hub,cy+hub,fill=bg,outline=accent,width=2,tags='wheel_all')
                dot=max(3,hub*0.32)
                self.create_oval(cx-dot,cy-dot,cx+dot,cy+dot,fill=accent,outline='',tags='wheel_all')
                pw=max(8,min(16,r*0.08));ph=max(12,min(26,r*0.14))
                self.create_polygon(cx-pw,cy-r-ph*0.45,cx+pw,cy-r-ph*0.45,cx,cy-r+ph*0.65,
                    fill=accent,outline=bg,width=1,tags='wheel_all')
            self.detail_item=self.create_text(w/2,h-18,text='',fill=muted,anchor='center',tags='wheel_all',width=w-28,
                font=('Microsoft YaHei UI',-detail_px))
        else:
            # Fast path: only update arc start angles and label coordinates during spin.
            for arc_id,text_id,cum,extent,single in self.slices:
                if not single:
                    self.itemconfigure(arc_id,start=angle+cum)
                if text_id is not None:
                    dist=r*(0.5 if single else 0.62)
                    mid=math.radians(angle+cum+extent/2)
                    self.coords(text_id,cx+dist*math.cos(mid),cy-dist*math.sin(mid))
        self.itemconfigure(self.title_item,text=self._fit(title,w-36,title_px,False))
        self.itemconfigure(self.prize_item,text=self._fit(prize,w-36,prize_px,True))
        self.itemconfigure(self.detail_item,text=self.hover_text if (self.hover_text and state not in ('rolling','revealing')) else detail)

    def on_motion(self,event):
        _,_,items,state,detail,angle,_=self.data
        if state in ('rolling','revealing') or not items or not self.wheel_geom or not self.detail_item:
            return
        cx,cy,r=self.wheel_geom
        dx,dy=event.x-cx,cy-event.y
        dist=math.hypot(dx,dy)
        if dist>r or dist<r*0.12:
            if self.hover_text is not None:
                self.hover_text=None
                self.itemconfigure(self.detail_item,text=detail)
            return
        deg=(math.degrees(math.atan2(dy,dx))-angle)%360.0
        total=sum(w for _,w in items)
        if total<=0:return
        cum=0.0
        for name,weight in items:
            extent=360.0*weight/total
            if cum<=deg<=cum+extent or cum+extent>=359.999:
                text=f'悬停：{name}（{weight/total*100:.1f}%） · 点击轮盘开始'
                if self.hover_text!=text:
                    self.hover_text=text
                    self.itemconfigure(self.detail_item,text=text)
                return
            cum+=extent

    def on_leave(self,event=None):
        if self.hover_text is not None:
            self.hover_text=None
            if self.detail_item:
                self.itemconfigure(self.detail_item,text=self.data[4])

    def _fit(self,text,max_width,px,bold=False):
        text=str(text)
        if len(text)>40:text=text[:37]+'…'
        self._measure_font.configure(size=-px,weight='bold' if bold else 'normal')
        if self._measure_font.measure(text)<=max_width:return text
        while text and self._measure_font.measure(text+'…')>max_width:text=text[:-1]
        return (text+'…') if text else ''

    def _fit_slice(self,text,max_width,px):
        text=str(text)
        if len(text)>24:text=text[:21]+'…'
        self._measure_font.configure(size=-px,weight='bold')
        measured=self._measure_font.measure(text)
        if measured>max_width:
            px=max(10,int(px*max_width/max(1,measured)))
            self._measure_font.configure(size=-px,weight='bold')
            while text and self._measure_font.measure(text+'…')>max_width:text=text[:-1]
            if text and self._measure_font.measure(text)<measured:text=(text+'…') if len(text)<len(str(text)) else text
        return (text or '…'),px

    def celebrate(self):
        self.stop_party()
        if not self.winfo_ismapped():return
        def frame(step=0):
            if not self.winfo_ismapped() or step>=12:
                self.stop_party();return
            shade=round(32+(180-32)*((step%2)))
            self.itemconfigure('wheel_ring',outline=f'#{shade:02x}{shade:02x}{shade:02x}',width=3 if step%2==0 else 2)
            self.party_job=self.after(90,lambda:frame(step+1))
        frame()
