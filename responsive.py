"""Shared responsive layout primitives; all measurements respect CTk scaling."""
import customtkinter as ctk
import weakref
from customtkinter.windows.widgets import ctk_scrollable_frame

_ScrollbarBase = ctk.CTkScrollbar

class SmoothScrollbar(_ScrollbarBase):
    """Skip redundant scrollbar redraws while preserving CTk paint ordering."""
    def set(self,start_value,end_value):
        start,end=float(start_value),float(end_value)
        if abs(start-self._start_value)<1e-6 and abs(end-self._end_value)<1e-6:return
        self._start_value,self._end_value=start,end
        self._draw()

# Scoped to this application process, leaving installed library files untouched.
ctk_scrollable_frame.CTkScrollbar = SmoothScrollbar
ctk.CTkScrollbar = SmoothScrollbar

class FlowFrame(ctk.CTkFrame):
    """Wrap controls onto the next line instead of squeezing or clipping them."""
    def __init__(self, master, **kwargs):
        super().__init__(master, **kwargs)
        self._flow_signature = None
        self.grid_propagate(False)
        self._flow_job=None
        self._placements={}
        self.bind('<Configure>', self.queue_reflow, add='+')
        self.bind('<Map>', self.queue_reflow, add='+')
        self.bind('<Destroy>',self.cancel_reflow,add='+')

    def cancel_reflow(self,event=None):
        if self._flow_job is not None:self.after_cancel(self._flow_job);self._flow_job=None

    def queue_reflow(self,event=None):
        if self._flow_job is None:self._flow_job=self.after(24,self.reflow)

    def reflow(self, event=None):
        self._flow_job=None
        children = [w for w in self.winfo_children() if w.winfo_manager() in ('pack','grid')]
        width = self.winfo_width()
        signature = (width, tuple((str(w),w.winfo_reqwidth(),w.winfo_reqheight()) for w in children))
        if signature == self._flow_signature or width <= 1: return
        self._flow_signature = signature
        scale = self._get_widget_scaling()
        gap = round(10*scale)
        x, row, col, row_height, total = 0, 0, 0, 0, 0
        for child in children:
            if child.winfo_manager()=='pack':child.pack_forget()
        for child in children:
            w, h = child.winfo_reqwidth()+gap, child.winfo_reqheight()+gap
            if x and x+w > width:
                total += row_height
                row, col, x, row_height = row+1, 0, 0, 0
            if self._placements.get(child)!=(row,col):
                child.grid(row=row,column=col,sticky='w',padx=(0,10),pady=5)
                self._placements[child]=(row,col)
            x += w
            col += 1
            row_height = max(row_height,h)
        height=max(1,(total+row_height)/scale)
        if abs(self.cget('height')-height)>1:self.configure(height=height)

class ResponsiveLayout:
    def install_responsive_layout(self, side, main):
        self.sidebar, self.main_panel = side, main
        self.sidebar_overlay = False
        self.compact_layout = None
        self.resize_job = None
        self._body_margins=None
        self.bind('<Configure>', self.queue_layout, add='+')
        self.body.bind('<Configure>', self.queue_layout, add='+')
        self.bind('<Button-1>', self._dismiss_sidebar_on_click, add='+')
        self.bind('<Escape>', self._dismiss_sidebar_on_escape, add='+')
        self.after_idle(self.apply_layout)

    def queue_layout(self,event=None):
        if event is not None and event.widget not in (self,self.body): return
        if self.resize_job is None:self.resize_job = self.after(32,self.apply_layout)

    def apply_layout(self):
        self.resize_job = None
        scale=self._get_window_scaling()
        width=self.winfo_width()/scale
        compact=width<1020
        if compact != self.compact_layout:
            self.sidebar.place_forget()
            self.sidebar.pack_forget()
            self.sidebar_overlay=False
            if not compact: self.sidebar.pack(side='left',fill='y',before=self.main_panel)
            self.compact_layout=compact
        margin=16 if width<700 else 26 if compact else 42
        margins=(margin,16 if compact else 30)
        if margins!=self._body_margins:
            self._body_margins=margins
            self.body._parent_frame.pack_configure(padx=margin,pady=(margins[1],16))
            self.menu_button.configure(text='☰  工具' if compact else '☰')
            if compact:self.menu_button.pack(side='left',padx=(12,0),before=self.breadcrumb)
            else:self.menu_button.pack_forget()
        # Keep a readable minimum page height, with vertical scrolling on short screens.
        viewport=self.body._parent_canvas.winfo_height()/self.body._get_widget_scaling()
        page=self.pages.get(self.active_builder)
        height=max(680,round(viewport-4))
        if self.active_builder=='time_page' and hasattr(self,'time_frames'):
            selected=self.time_frames.get(self.time_tabs.get())
            if selected is not None:
                sync_height=self.time_source.master.winfo_reqheight() if hasattr(self,'time_source') else 0
                height=max(height,(selected.winfo_reqheight()+self.time_tabs.winfo_reqheight()+sync_height)/self.body._get_widget_scaling()+54)
        if self.active_builder!='time_page' and page is not None:
            requested=0
            for child in page.pack_slaves():
                padding=child.pack_info().get('pady',0)
                if isinstance(padding,(tuple,list)):padding=sum(map(float,padding))
                else:padding=float(padding)*2
                requested+=child.winfo_reqheight()+padding
            height=max(height,requested/self.body._get_widget_scaling()+8)
        if page is not None and abs(page.cget('height')-height)>1:page.configure(height=height)
        if hasattr(self,'shutdown_wheel'):
            available_w=self.body._parent_canvas.winfo_width()/self.body._get_widget_scaling()-36
            self.shutdown_wheel.set_scale(self.body._get_widget_scaling(), available_w if available_w>100 else None)

    def toggle_sidebar(self):
        if self.compact_layout:
            if self.sidebar_overlay:
                self.sidebar.place_forget()
            else:
                self.sidebar.place(x=0,y=0,relheight=1)
                self.sidebar.lift()
            self.sidebar_overlay=not self.sidebar_overlay
        else:
            self.sidebar.pack_forget()
            self.compact_layout=True
            self.toggle_sidebar()

    def dismiss_sidebar(self):
        if self.sidebar_overlay:
            self.sidebar.place_forget()
            self.sidebar_overlay=False

    def _dismiss_sidebar_on_click(self,event):
        if not self.sidebar_overlay:return
        widget=event.widget
        sidebar_path=str(self.sidebar)
        menu_path=str(self.menu_button)
        wpath=str(widget)
        if wpath==sidebar_path or wpath.startswith(sidebar_path+'.') or wpath==menu_path or wpath.startswith(menu_path+'.'):
            return
        self.dismiss_sidebar()

    def _dismiss_sidebar_on_escape(self,event=None):
        if self.sidebar_overlay:
            self.dismiss_sidebar()
            return 'break'

    def adaptive_label(self,label,maximum):
        if not hasattr(self,'_label_groups'):
            self._label_groups=weakref.WeakKeyDictionary()
            self._label_jobs=weakref.WeakKeyDictionary()
            self._label_widths=weakref.WeakKeyDictionary()
        parent=label.master
        if parent not in self._label_groups:
            self._label_groups[parent]=[]
            parent.bind('<Configure>',lambda e,p=parent:self.queue_labels(p,e.width),add='+')
            parent.bind('<Map>',lambda e,p=parent:self.queue_labels(p),add='+')
        self._label_groups[parent].append((weakref.ref(label),maximum))
        self.queue_labels(parent)

    def queue_labels(self,parent,width=None):
        if not parent.winfo_exists():return
        if width is not None:
            if self._label_widths.get(parent)==width:return
            self._label_widths[parent]=width
        elif parent in self._label_jobs:
            return
        previous=self._label_jobs.pop(parent,None)
        if previous is not None:self.after_cancel(previous)
        self._label_jobs[parent]=self.after(90,lambda:self.resize_labels(parent))

    def resize_labels(self,parent):
        self._label_jobs.pop(parent,None)
        if not parent.winfo_exists() or not parent.winfo_ismapped():return
        scale=parent._get_widget_scaling()
        width=parent.winfo_width()/scale
        if width<30:return
        grid=[]
        for child in parent.winfo_children():
            if child.winfo_manager()=='grid':grid.append((child,child.grid_info()))
        alive=[]
        for ref,maximum in self._label_groups.get(parent,[]):
            label=ref()
            if label is None or not label.winfo_exists():continue
            alive.append((ref,maximum))
            if not label.winfo_ismapped():continue
            reserve=24
            info=label.grid_info()
            if info:
                own_row=int(info['row'])
                reserve+=sum(w.winfo_reqwidth()/scale+20 for w,g in grid if int(g['row'])<=own_row<int(g['row'])+int(g.get('rowspan',1)) and int(g['column'])>int(info['column']))
            wrap=max(60,min(maximum,width-label.winfo_x()/scale-reserve))
            wrap=max(60,int(wrap/12)*12)
            if abs(label.cget('wraplength')-wrap)>=10:label.configure(wraplength=wrap)
        self._label_groups[parent]=alive
