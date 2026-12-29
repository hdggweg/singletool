import os
import queue
import threading
from pathlib import Path
from tkinter import filedialog,messagebox,TclError
import customtkinter as ctk
from styled_controls import ChevronOptionMenu
from responsive import FlowFrame
import utility_ops as ops
import theme

BG,PANEL,FG,MUTED='#ffffff','#f7f7f8','#202123','#77797e'

class UtilityTools:
    def tool_task(self,key,operation,done,button,status):
        if not hasattr(self,'utility_jobs'):self.utility_jobs={}
        if key in self.utility_jobs:return
        events=queue.Queue();self.utility_jobs[key]=events
        button.configure(state='disabled');status.configure(text='正在处理，请稍候…')
        def worker():
            try:events.put((True,operation()))
            except Exception as exc:events.put((False,str(exc)))
        def poll():
            try:ok,result=events.get_nowait()
            except queue.Empty:self.after(100,poll);return
            self.utility_jobs.pop(key,None);button.configure(state='normal')
            if ok:
                try:done(result)
                except Exception as exc:status.configure(text='显示结果失败：'+str(exc))
            else:status.configure(text='操作失败：'+result)
        threading.Thread(target=worker,daemon=True).start();self.after(100,poll)

    def text_result(self,parent,height=150):
        t=theme.current()
        box=ctk.CTkTextbox(parent,fg_color=t['panel'],text_color=t['fg'],corner_radius=14,height=height,font=('Microsoft YaHei UI',12),wrap='word')
        box.pack(fill='both',expand=True,pady=(0,12));box.configure(state='disabled');return box

    def set_result(self,box,text):
        box.configure(state='normal');box.delete('1.0','end');box.insert('1.0',text);box.configure(state='disabled')

    def copy_result(self,box,status):
        text=box.get('1.0','end-1c')
        if not text:status.configure(text='暂无可复制内容');return
        try:
            self.clipboard_clear();self.clipboard_append(text);status.configure(text='已复制结果')
        except TclError:status.configure(text='剪贴板暂时不可用，请重试。')

    def entry_group(self,parent,title,default,width=80):
        t=theme.current()
        group=ctk.CTkFrame(parent,fg_color='transparent');group.pack(side='left')
        self.label(group,title,size=12,color=MUTED).pack(side='left',padx=(0,8))
        entry=ctk.CTkEntry(group,width=width,height=38,fg_color=t['bg'],text_color=t['fg'],placeholder_text_color=t['muted'],border_color=t['border'],font=('Microsoft YaHei UI',13));entry.insert(0,default);entry.pack(side='left');return entry

    def diagnostic_page(self,page):
        self.heading(page,'网络诊断','测试指定域名或 IP 的 Ping、DNS 解析与 TCP 端口连通性。')
        bar=FlowFrame(page,fg_color='transparent');bar.pack(fill='x',pady=(0,14))
        self.diag_kind=ChevronOptionMenu(bar,values=['Ping','DNS 解析','端口检测'],command=self.update_diag_fields,height=38);self.diag_kind.pack(side='left')
        self.diag_host=self.entry_group(bar,'目标','www.baidu.com',200)
        self.diag_port=self.entry_group(bar,'端口','443',70)
        self.diag_host.bind('<Return>',lambda e:self.start_diagnostic())
        self.diag_port.bind('<Return>',lambda e:self.start_diagnostic())
        self.update_diag_fields()
        actions=FlowFrame(page,fg_color='transparent');actions.pack(fill='x',pady=(0,14))
        self.diag_run=self.button(actions,'开始诊断',self.start_diagnostic,True);self.diag_run.pack(side='left')
        self.button(actions,'复制结果',lambda:self.copy_result(self.diag_output,self.diag_status)).pack(side='left')
        self.diag_output=self.text_result(page)
        self.diag_status=self.label(page,'仅在点击后发起测试；端口仅用于 TCP 检测。任务最长约 20 秒，DNS 超时由 Windows 控制。',size=12,color=MUTED,wraplength=740);self.diag_status.pack(anchor='w')

    def update_diag_fields(self,value=None):
        kind=value or self.diag_kind.get()
        self.diag_port.configure(state='normal' if kind=='端口检测' else 'disabled')

    def start_diagnostic(self):
        try:
            kind,host,port=self.diag_kind.get(),ops.clean_host(self.diag_host.get()),self.diag_port.get().strip()
            if kind=='端口检测':
                try:
                    num=int(port)
                except ValueError:
                    raise ValueError('端口必须是 1–65535 的整数') from None
                if not 1<=num<=65535:raise ValueError('端口范围为 1–65535')
        except ValueError as exc:self.diag_status.configure(text=str(exc));return
        def done(text):self.set_result(self.diag_output,text);self.diag_status.configure(text='测试完成。失败可能由目标或网络策略引起，可换一种检测方式交叉验证。')
        self.tool_task('diagnostic',lambda:ops.diagnose(kind,host,port),done,self.diag_run,self.diag_status)

    def image_tools_page(self,page):
        self.heading(page,'图片工具箱','批量转换、压缩、缩放图片或生成 Windows 图标。')
        self.image_inputs=[];self.image_output_dir=Path.home()/'Pictures'/'lzk的大作'
        actions=FlowFrame(page,fg_color='transparent');actions.pack(fill='x',pady=(0,10))
        self.button(actions,'选择图片',self.choose_images).pack(side='left')
        self.button(actions,'清空已选',self.clear_images).pack(side='left')
        self.button(actions,'输出文件夹',self.choose_image_folder).pack(side='left')
        self.button(actions,'打开输出目录',self.open_image_folder).pack(side='left')
        self.image_run=self.button(actions,'开始处理',self.process_images,True);self.image_run.pack(side='left')
        self.image_selection=self.label(page,'尚未选择图片',size=12,color=MUTED,wraplength=740);self.image_selection.pack(anchor='w',pady=(0,8))
        self.image_folder_label=self.label(page,str(self.image_output_dir),size=11,color=MUTED,wraplength=740);self.image_folder_label.pack(anchor='w',pady=(0,14))
        fields=FlowFrame(page,fg_color='transparent');fields.pack(fill='x',pady=(0,14))
        self.image_format=ChevronOptionMenu(fields,values=['JPEG','PNG','WEBP','ICO'],command=self.update_image_fields,height=38,width=110);self.image_format.pack(side='left')
        self.image_width=self.entry_group(fields,'最大宽','0')
        self.image_height=self.entry_group(fields,'最大高','0')
        self.image_quality=self.entry_group(fields,'质量','85',60)
        self.update_image_fields()
        self.label(page,'宽高 0 表示不限；保持比例，不放大。质量 1–95，仅 JPEG / WebP 生效。\nPNG 保留 16 位灰度精度；ICO 透明补边，遵循宽高限制，最大 256 像素。\n暂不处理动画及高位深彩色图。输出加后缀，保留原图。',size=11,color=MUTED,wraplength=740).pack(anchor='w',pady=(0,14))
        self.image_output=self.text_result(page,120)
        self.image_status=self.label(page,'等待选择图片。',size=12,color=MUTED,wraplength=740);self.image_status.pack(anchor='w')

    def update_image_fields(self,value=None):
        fmt=value or self.image_format.get()
        self.image_quality.configure(state='normal' if fmt in ('JPEG','WEBP') else 'disabled')

    def choose_images(self):
        if getattr(self,'utility_jobs',{}).get('images'):return
        files=filedialog.askopenfilenames(parent=self,title='选择一张或多张图片',filetypes=[('图片','*.jpg *.jpeg *.png *.webp *.bmp *.tif *.tiff *.ico'),('所有文件','*.*')])
        if files:
            self.image_inputs=list(files)
            preview='、'.join(Path(f).name for f in files[:2])+(' 等' if len(files)>2 else '')
            self.image_selection.configure(text=f'已选 {len(files)} 张 · {preview}')

    def clear_images(self):
        if getattr(self,'utility_jobs',{}).get('images'):return
        self.image_inputs=[]
        self.image_selection.configure(text='尚未选择图片')
        self.image_status.configure(text='已清空已选图片。')

    def open_image_folder(self):
        folder=self.image_output_dir
        try:
            folder.mkdir(parents=True,exist_ok=True)
            os.startfile(str(folder))
        except OSError as exc:
            self.image_status.configure(text=f'无法打开目录：{exc}')

    def choose_image_folder(self):
        if getattr(self,'utility_jobs',{}).get('images'):return
        path=filedialog.askdirectory(parent=self,title='选择输出文件夹')
        if path:self.image_output_dir=Path(path);self.image_folder_label.configure(text=path)

    def process_images(self):
        try:
            if not self.image_inputs:raise ValueError('请先选择图片')
            try:
                width,height,quality=int(self.image_width.get().strip() or '0'),int(self.image_height.get().strip() or '0'),int(self.image_quality.get().strip() or '85')
            except ValueError:
                raise ValueError('宽高和质量必须是整数') from None
            if not 0<=width<=20000 or not 0<=height<=20000 or not 1<=quality<=95:raise ValueError('宽高范围 0–20000，质量范围 1–95')
        except ValueError as exc:self.image_status.configure(text=str(exc));return
        files,folder,fmt=list(self.image_inputs),self.image_output_dir,self.image_format.get()
        def operation():
            lines=[];success=0
            for source in files:
                try:
                    path,size,before,after=ops.convert_image(source,folder,fmt,width,height,quality)
                    lines.append(f'✓ {Path(source).name} → {path.name}\n   {size[0]}×{size[1]} · {before/1024:.1f} KB → {after/1024:.1f} KB\n   {path}')
                    success+=1
                except Exception as exc:lines.append(f'✗ {Path(source).name}：{exc}')
            return '\n\n'.join(lines),success
        def done(result):self.set_result(self.image_output,result[0]);self.image_status.configure(text=f'处理完成：{result[1]}/{len(files)} 张成功。输出文件大小可能因格式而增加。')
        self.tool_task('images',operation,done,self.image_run,self.image_status)

    def qr_page(self,page):
        t=theme.current()
        self.heading(page,'二维码工具','生成二维码或识别本地图片，离线处理。')
        self.qr_image=None
        self.qr_input=ctk.CTkTextbox(page,height=90,fg_color=t['panel'],text_color=t['fg'],corner_radius=12,font=('Microsoft YaHei UI',13));self.qr_input.pack(fill='x',pady=(0,12))
        self.qr_input.bind('<Control-Return>',lambda e:(self.generate_qr(),'break')[1])
        actions=FlowFrame(page,fg_color='transparent');actions.pack(fill='x',pady=(0,10))
        self.qr_generate=self.button(actions,'生成二维码',self.generate_qr,True);self.qr_generate.pack(side='left')
        self.button(actions,'保存 PNG',self.save_qr).pack(side='left')
        self.qr_read=self.button(actions,'识别本地图片',self.decode_qr);self.qr_read.pack(side='left')
        self.button(actions,'复制识别内容',lambda:self.copy_result(self.qr_output,self.qr_status)).pack(side='left')
        self.button(actions,'清空',self.clear_qr).pack(side='left')
        self.qr_preview=ctk.CTkLabel(page,text='二维码预览',height=180,text_color=t['muted'],fg_color=t['panel'],corner_radius=14)
        self.qr_preview.pack(fill='x',pady=(0,10))
        self.qr_output=self.text_result(page,70)
        self.qr_status=self.label(page,'上方输入待编码的文字或链接。识别内容仅显示，不会自动打开链接。',size=12,color=MUTED,wraplength=740);self.qr_status.pack(anchor='w')

    def generate_qr(self):
        text=self.qr_input.get('1.0','end-1c')
        def done(image):
            self.qr_image=image
            self.qr_ctk_image=ctk.CTkImage(light_image=image,dark_image=image,size=(180,180))
            self.qr_preview.configure(text='',image=self.qr_ctk_image)
            self.qr_status.configure(text='已生成。保存 PNG 保留原始清晰度，预览仅用于查看。')
        self.tool_task('qr_generate',lambda:ops.make_qr(text),done,self.qr_generate,self.qr_status)

    def save_qr(self):
        if self.qr_image is None:self.qr_status.configure(text='请先生成二维码');return
        path=filedialog.asksaveasfilename(parent=self,title='保存二维码',defaultextension='.png',initialfile='二维码.png',filetypes=[('PNG 图片','*.png')])
        if path:
            try:self.qr_image.save(path,format='PNG');self.qr_status.configure(text='二维码已保存：'+path)
            except Exception as exc:messagebox.showerror('保存失败',str(exc),parent=self)

    def clear_qr(self):
        if getattr(self,'utility_jobs',{}).get('qr_generate') or getattr(self,'utility_jobs',{}).get('qr_read'):return
        self.qr_input.delete('1.0','end')
        self.qr_image=None
        self.qr_preview.configure(text='二维码预览',image=None)
        self.set_result(self.qr_output,'')
        self.qr_status.configure(text='已清空。上方输入待编码的文字或链接。')

    def decode_qr(self):
        path=filedialog.askopenfilename(parent=self,title='选择含二维码的图片',filetypes=[('图片','*.png *.jpg *.jpeg *.webp *.bmp'),('所有文件','*.*')])
        if not path:return
        def done(text):self.set_result(self.qr_output,text);self.qr_status.configure(text='已识别，可复制内容。不会自动打开识别出的链接。')
        self.tool_task('qr_read',lambda:ops.read_qr(path),done,self.qr_read,self.qr_status)
