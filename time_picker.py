"""Inline three-column cyclic time picker, rendered as one continuous surface."""
import tkinter as tk
import theme

def _blend_hex(c1, c2, ratio):
    r1, g1, b1 = int(c1[1:3], 16), int(c1[3:5], 16), int(c1[5:7], 16)
    r2, g2, b2 = int(c2[1:3], 16), int(c2[3:5], 16), int(c2[5:7], 16)
    r = max(0, min(255, round(r1 + (r2 - r1) * ratio)))
    g = max(0, min(255, round(g1 + (g2 - g1) * ratio)))
    b = max(0, min(255, round(b1 + (b2 - b1) * ratio)))
    return f'#{r:02x}{g:02x}{b:02x}'

class InlineTimePicker(tk.Canvas):
    ROW = 36
    HEIGHT = 210
    COUNTS = (24, 60, 60)

    def __init__(self, parent, value='23:00:00', command=None):
        super().__init__(parent, width=440, height=self.HEIGHT, bg=theme.current()['surface'], bd=0,
                         highlightthickness=0, takefocus=True, cursor='hand2')
        self.positions = [float(n) for n in map(int, value.split(':'))]
        self.targets = self.positions.copy()
        self.command = command
        self.active = 0
        self.animations = [None]*3
        self.remainders = [0]*3
        self.last_value = self.get()
        self.scale = 1
        self.bind('<Configure>', lambda e: self.draw())
        self.bind('<MouseWheel>', self.wheel)
        self.bind('<ButtonPress-1>', self.press)
        self.bind('<B1-Motion>', self.drag)
        self.bind('<ButtonRelease-1>', self.release)
        self.bind('<Up>', lambda e: self.step(self.active,-1))
        self.bind('<Down>', lambda e: self.step(self.active,1))
        self.bind('<Left>', lambda e: self.select_column(-1))
        self.bind('<Right>', lambda e: self.select_column(1))
        self.bind('<FocusIn>', lambda e: self.draw())
        self.bind('<FocusOut>', lambda e: self.draw())
        self.bind('<Destroy>', self.stop_all)
        self.draw()

    def get(self):
        return ':'.join(f'{round(v)%count:02}' for v,count in zip(self.targets,self.COUNTS))

    def set_scale(self,scale,max_width=None):
        target_w=round(min(440,max(260,max_width))*scale) if max_width else round(440*scale)
        target_h=round(self.HEIGHT*scale)
        if abs(scale-self.scale)<.01 and abs(int(self.cget('width'))-target_w)<=2:return
        self.scale=scale
        self.configure(width=target_w,height=target_h)
        self.draw()

    def notify(self):
        value = self.get()
        if value != self.last_value:
            self.last_value = value
            if self.command: self.command(value)

    def stop(self, column):
        if self.animations[column] is not None:
            self.after_cancel(self.animations[column])
            self.animations[column] = None

    def stop_all(self, event=None):
        for i in range(3): self.stop(i)

    def geometry_values(self):
        configured=int(self.cget('width'))
        width = max(self.winfo_width(), configured) if self.winfo_width() <= 1 else self.winfo_width()
        column = width/3
        return width, column, 115*self.scale

    def apply_theme(self):
        self.configure(bg=theme.current()['surface'])
        self.draw()

    def draw(self):
        self.delete('all')
        t = theme.current()
        width, column, center = self.geometry_values()
        # A single rounded selection band runs behind all three columns.
        scale=self.scale
        x1,y1,x2,y2,r = 8*scale,center-self.ROW*scale/2,width-8*scale,center+self.ROW*scale/2,13*scale
        self.create_polygon(x1+r,y1,x2-r,y1,x2,y1,x2,y1+r,x2,y2-r,x2,y2,x2-r,y2,x1+r,y2,x1,y2,x1,y2-r,x1,y1+r,x1,y1, smooth=True,fill=t['pill_bg'],outline='')
        for i,(position,count) in enumerate(zip(self.positions,self.COUNTS)):
            x = column*(i+.5)
            for n in range(round(position)-3,round(position)+4):
                y = center+(n-position)*self.ROW*scale
                if y < 40*scale or y > 201*scale: continue
                distance = abs(y-center)/(self.ROW*scale)
                fade = min(0.82, distance * 0.34)
                color = _blend_hex(t['fg'], t['surface'], fade)
                size = round(28-5*min(distance,2))
                self.create_text(x,y,text=f'{n%count:02}',fill=color,font=('Segoe UI',-round(size*1.3*scale),'normal'))
            label_color = t['fg'] if self.focus_get()==self and self.active==i else t['muted']
            self.create_rectangle(x-36*scale,0,x+36*scale,35*scale,fill=t['surface'],outline='')
            self.create_text(x,16*scale,text=('小时','分钟','秒')[i],font=('Microsoft YaHei UI',-round(14*scale)),fill=label_color)
        for i in (1,2):
            self.create_text(column*i,center,text=':',font=('Segoe UI',-round(27*scale)),fill=t['muted'])

    def move_to(self, column, value):
        self.stop(column)
        self.targets[column] = float(value)
        start = self.positions[column]
        self.notify()
        def frame(n=1):
            t = n/10
            self.positions[column] = start+(self.targets[column]-start)*(1-(1-t)**3)
            self.draw()
            if n < 10: self.animations[column] = self.after(16,lambda:frame(n+1))
            else:
                self.animations[column] = None
                self.positions[column] = self.targets[column] = self.targets[column]%self.COUNTS[column]
                self.draw()
        frame()
        return 'break'

    def step(self, column, amount): return self.move_to(column,round(self.targets[column])+amount)

    def column_at(self,x):
        return max(0,min(2,int(x/(self.winfo_width()/3))))

    def select_column(self,amount):
        self.active=(self.active+amount)%3
        self.draw()
        return 'break'

    def wheel(self,event):
        self.focus_set()
        self.active=self.column_at(event.x)
        self.remainders[self.active]+=event.delta
        amount=int(self.remainders[self.active]/120)
        if amount:
            self.remainders[self.active]-=amount*120
            self.step(self.active,-amount)
        return 'break'

    def press(self,event):
        self.focus_set()
        self.active=self.column_at(event.x)
        self.stop(self.active)
        self.press_y=event.y
        self.press_value=self.positions[self.active]
        self.draw()

    def drag(self,event):
        self.positions[self.active]=self.targets[self.active]=self.press_value-(event.y-self.press_y)/(self.ROW*self.scale)
        self.notify()
        self.draw()

    def release(self,event):
        if abs(event.y-self.press_y)<4:
            return self.step(self.active,round((event.y-115*self.scale)/(self.ROW*self.scale)))
        return self.move_to(self.active,round(self.positions[self.active]))
