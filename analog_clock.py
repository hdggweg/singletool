"""Responsive, smoothly animated analog clock drawn without image assets."""
import math
import datetime as dt
import tkinter as tk
import theme

def hand_angles(value):
    seconds=value.second+value.microsecond/1_000_000
    minutes=value.minute+seconds/60
    hours=value.hour%12+minutes/60
    return hours*30,minutes*6,seconds*6

class AnalogClock(tk.Canvas):
    def __init__(self,parent,now=None,on_time=None):
        super().__init__(parent,bg=theme.current()['panel'],height=310,bd=0,highlightthickness=0)
        self.now=now or (lambda:dt.datetime.now().astimezone())
        self.on_time=on_time
        self.job=None
        self.face_job=None
        self.face_geometry=None
        self.hands=[]
        self.bind('<Configure>',self.queue_face)
        self.bind('<Map>',self.queue_face)
        self.bind('<Destroy>',self.stop)
        self.tick()

    def stop(self,event=None):
        if self.face_job is not None:
            self.after_cancel(self.face_job)
            self.face_job=None
        if self.job is not None:
            self.after_cancel(self.job)
            self.job=None

    def point(self,angle,length):
        radians=math.radians(angle)
        return self.cx+math.sin(radians)*length,self.cy-math.cos(radians)*length

    def queue_face(self,event=None):
        if self.face_job is None:self.face_job=self.after(32,self.draw_face)

    def apply_theme(self):
        self.configure(bg=theme.current()['panel'])
        self.face_geometry=None
        self.draw_face()

    def draw_face(self,event=None):
        self.face_job=None
        w,h=self.winfo_width(),self.winfo_height()
        if w<10 or h<10:return
        if self.face_geometry==(w,h):return
        radius=min(w,h)*.46
        if self.face_geometry is not None and abs(radius-self.radius)<1:
            self.move('all',w/2-self.cx,h/2-self.cy)
            self.cx,self.cy=w/2,h/2
            self.face_geometry=(w,h)
            self.update_hands()
            return
        t=theme.current()
        self.face_geometry=(w,h)
        self.delete('all')
        self.cx,self.cy=w/2,h/2
        self.radius=min(w,h)*.46
        r=self.radius
        self.create_oval(self.cx-r,self.cy-r,self.cx+r,self.cy+r,fill=t['bg'],outline=t['border'],width=max(1,r*.008))
        for i in range(60):
            major=i%5==0
            self.create_line(*self.point(i*6,r*.87 if major else r*.92),*self.point(i*6,r*.97),fill=t['fg'] if major else t['border'],width=max(1,r*(.014 if major else .007)),capstyle='round')
        for n in range(1,13):
            self.create_text(*self.point(n*30,r*.74),text=str(n),fill=t['fg'],font=('Segoe UI',-max(10,round(r*.14))))
        self.hands=[self.create_line(0,0,0,0,fill=color,width=max(1,r*thickness),capstyle='round') for color,thickness in [(t['fg'],.045),(t['fg'],.028),('#ef4545',.012)]]
        dot=max(3,r*.035)
        self.create_oval(self.cx-dot,self.cy-dot,self.cx+dot,self.cy+dot,fill='#ef4545',outline='')
        self.update_hands()

    def update_hands(self):
        if len(self.hands)!=3:return
        value=self.now()
        for item,angle,length in zip(self.hands,hand_angles(value),(.48,.68,.84)):
            self.coords(item,*self.point(angle,-self.radius*.13),*self.point(angle,self.radius*length))
        if self.on_time:self.on_time(value)

    def tick(self):
        # Hidden pages and minimized windows need no animation work.
        visible=self.winfo_ismapped() and self.winfo_toplevel().state()!='iconic'
        if visible:self.update_hands()
        self.job=self.after(33 if visible else 500,self.tick)
