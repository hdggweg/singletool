from responsive import FlowFrame
import datetime as dt
import queue
import threading
from tkinter import TclError
import customtkinter as ctk
import network_info
import theme

BG, PANEL, FG, MUTED = '#ffffff', '#f7f7f8', '#202123', '#77797e'

class NetworkInfoTools:
    def network_info_page(self,page):
        t = theme.current()
        self.heading(page,'网络信息', '查看公网出口、局域网地址与网卡配置。')
        bar = FlowFrame(page,fg_color='transparent')
        bar.pack(fill='x',pady=(0,16))
        self.net_refresh = self.button(bar,'刷新信息',self.refresh_network_info,True)
        self.net_refresh.pack(side='left',padx=(0,12))
        self.net_copy = self.button(bar,'复制全部',self.copy_network_info)
        self.net_copy.pack(side='left',padx=(0,18))
        self.net_online = ctk.CTkCheckBox(bar,text='查询公网 IP',font=('Microsoft YaHei UI',12),text_color=t['fg'],fg_color=t['primary_bg'],hover_color=t['primary_hover'],border_color=t['muted'],checkmark_color=t['primary_fg'],checkbox_width=18,checkbox_height=18)
        self.net_online.select()
        self.net_online.pack(side='left')
        public = ctk.CTkFrame(page,fg_color='transparent')
        public.pack(fill='x',pady=(0,16))
        self.net_public_cards = []
        self.net_public_labels = {}
        self.net_public_copy = {}
        self.net_geo_labels = {}
        self.net_geo_copy = {}
        for i,version in enumerate((4,6)):
            public.grid_columnconfigure(i,weight=1,uniform='ip')
            card=ctk.CTkFrame(public,fg_color=t['panel'],corner_radius=16)
            card.grid(row=0,column=i,sticky='nsew',padx=(0,12 if i==0 else 0))
            self.net_public_cards.append(card)
            header=ctk.CTkFrame(card,fg_color='transparent')
            header.pack(fill='x',padx=18,pady=(10,5))
            self.label(header,f'公网 IPv{version}',size=12,color=MUTED).pack(side='left')
            copy=self.small_network_copy(header,f'公网 IPv{version}', '',enabled=False)
            copy.pack(side='right')
            self.net_public_copy[version]=copy
            value=self.label(card,'等待查询',size=17,wraplength=330)
            value.pack(anchor='w',padx=18,pady=(0,16))
            self.net_public_labels[version]=value
            geo=ctk.CTkFrame(card,fg_color='transparent')
            geo.pack(fill='x',padx=18,pady=(0,10))
            self.label(geo,'IP 归属地',size=11,color=MUTED).pack(side='left')
            geo_copy=self.small_network_copy(geo,f'IPv{version} 归属地','',enabled=False)
            geo_copy.pack(side='right');self.net_geo_copy[version]=geo_copy
            label=self.label(card,'等待查询',size=12,color=MUTED,wraplength=330)
            label.pack(anchor='w',padx=18,pady=(0,16));self.net_geo_labels[version]=label
        public.bind('<Configure>',lambda e:self.layout_public_cards(public),add='+')
        self.net_status=self.label(page,'',size=12,color='#4e655d',wraplength=740)
        self.net_status.pack(anchor='w',pady=(0,10))
        self.net_cards=ctk.CTkScrollableFrame(page,fg_color=t['bg'],corner_radius=0)
        self.net_cards.pack(fill='both',expand=True)
        self.label(page,'IP 归属地为近似登记位置，不是设备精确定位；缺失或不同服务结果可能存在差异。\n查询会向归属地服务发送公网 IP；关闭公网查询可仅查看本地信息。',size=11,color=MUTED,wraplength=740).pack(anchor='w',pady=(12,0))
        self.net_loading=False
        self.net_snapshot={}

    def layout_public_cards(self,parent):
        columns=2 if parent.winfo_width()/parent._get_widget_scaling()>=620 else 1
        if getattr(self,'_public_columns',None)==columns:
            self.queue_layout()
            return
        self._public_columns=columns
        for col in range(2):parent.grid_columnconfigure(col,weight=1 if col<columns else 0,uniform='ip' if col<columns else '')
        for i,card in enumerate(self.net_public_cards):card.grid(row=i//columns,column=i%columns,sticky='nsew',padx=(0,8),pady=4)
        self.queue_layout()

    def refresh_network_info(self):
        if self.net_loading: return
        self.net_loading=True
        self.net_snapshot={}
        self.net_events=queue.Queue()
        self.net_pending=3 if self.net_online.get() else 1
        self.net_refresh.configure(state='disabled')
        self.net_copy.configure(state='disabled')
        self.net_online.configure(state='disabled')
        self.net_status.configure(text='正在读取网卡信息…')
        for child in self.net_cards.winfo_children(): child.destroy()
        for value in self.net_public_labels.values(): value.configure(text='正在查询…' if self.net_online.get() else '未启用公网查询')
        for button in self.net_public_copy.values(): button.configure(state='disabled')
        for label in self.net_geo_labels.values():label.configure(text='等待 IP 查询…' if self.net_online.get() else '未启用公网查询')
        for button in self.net_geo_copy.values():button.configure(state='disabled')
        def worker(kind,operation):
            try: self.net_events.put((kind,True,operation()))
            except Exception as exc: self.net_events.put((kind,False,str(exc)))
        threading.Thread(target=worker,args=('local',network_info.local_info),daemon=True).start()
        if self.net_online.get():
            for version in (4,6):
                threading.Thread(target=worker,args=(version,lambda v=version:network_info.public_ip(v)),daemon=True).start()
        self.after(100,self.poll_network_info)

    def poll_network_info(self):
        while True:
            try: kind,ok,value=self.net_events.get_nowait()
            except queue.Empty: break
            self.net_pending-=1
            if kind=='local':
                if ok:
                    self.net_snapshot['local']=value
                    self.render_network_adapters(value)
                else:
                    self.net_snapshot['local_error']=value
                    self.label(self.net_cards,'本地信息读取失败：'+value,size=13,color=MUTED,wraplength=650).pack(anchor='w',padx=12,pady=18)
            elif isinstance(kind,tuple) and kind[0]=='geo':
                version=kind[1]
                if ok:
                    text=network_info.geo_text(value)
                    self.net_snapshot[f'geo{version}']=value
                    self.net_geo_labels[version].configure(text=text+'\n来源：'+value['source'])
                    self.net_geo_copy[version].configure(state='normal',command=lambda v=version,t=text:self.copy_network_value(f'IPv{v} 归属地',t))
                else:
                    self.net_geo_labels[version].configure(text=str(value))
            else:
                text=value if ok else str(value)
                self.net_snapshot[kind]=text
                self.net_snapshot[f'{kind}_ok']=ok
                self.net_public_labels[kind].configure(text=text)
                if ok:
                    self.net_public_copy[kind].configure(state='normal',command=lambda k=kind,v=value:self.copy_network_value(f'公网 IPv{k}',v))
                    self.net_pending+=1
                    self.net_geo_labels[kind].configure(text='正在查询归属地…')
                    def geo_worker(version=kind,ip=value,events=self.net_events):
                        try:events.put((('geo',version),True,network_info.lookup_geo(ip)))
                        except Exception as exc:events.put((('geo',version),False,str(exc)))
                    threading.Thread(target=geo_worker,daemon=True).start()
                else:self.net_geo_labels[kind].configure(text='未获得公网 IP，无法查询归属地')
            self.update_ipv6_diagnostic()
        if self.net_pending:
            self.after(100,self.poll_network_info)
        else:
            self.net_loading=False
            hostname=self.net_snapshot.get('local',{}).get('hostname','本机')
            self.net_status.configure(text=f'{hostname} · 已刷新 {dt.datetime.now():%H:%M:%S} · 查询失败的项目可稍后重试')
            self.net_refresh.configure(state='normal')
            self.net_copy.configure(state='normal')
            self.net_online.configure(state='normal')

    def render_network_adapters(self,data):
        t=theme.current()
        host=ctk.CTkFrame(self.net_cards,fg_color=t['panel'],corner_radius=12)
        host.pack(fill='x',pady=(0,12))
        host.grid_columnconfigure(1,weight=1)
        self.network_detail_row(host,0,'主机名',data['hostname'])
        addresses,diagnostic=network_info.ipv6_summary(data)
        self.network_detail_row(host,1,'IPv6 分配状态',diagnostic)
        for index,address in enumerate(addresses or ['未检测到'],2):
            self.network_detail_row(host,index,'本机全局 IPv6',address)
        if not data['adapters']:
            self.label(self.net_cards,'未检测到可显示的网卡。',size=13,color=MUTED).pack(pady=20)
        for adapter in data['adapters']:
            card=ctk.CTkFrame(self.net_cards,fg_color=t['panel'],corner_radius=16)
            card.pack(fill='x',pady=(0,12))
            details=ctk.CTkFrame(card,fg_color='transparent')
            details.pack(fill='x',padx=8,pady=12)
            details.grid_columnconfigure(1,weight=1)
            rows=[('网卡名称',adapter.get('name') or '未提供'),('网卡型号',adapter.get('description') or '未提供'),('接口索引',str(adapter.get('index') if adapter.get('index') is not None else '未知'))]
            rows.extend(network_info.adapter_details(adapter))
            if adapter.get('dhcp_server'): rows.append(('DHCP 服务器',adapter['dhcp_server']))
            row=0
            for key,value in rows:
                if key=='DHCP': value=value.split(' · ')[0]
                values=value.split(' / ') if key=='子网掩码 / 前缀' else value.split('\n')
                for number,part in enumerate(values,1):
                    title=key if len(values)==1 else f'{key} ({number})'
                    self.network_detail_row(details,row,title,part)
                    row+=1

    def small_network_copy(self,parent,title,value,enabled=True):
        button=self.button(parent,'复制',lambda:self.copy_network_value(title,value))
        button.configure(width=48,height=28,corner_radius=8,font=('Microsoft YaHei UI',11),fg_color=theme.current()['pill_bg'])
        if not enabled: button.configure(state='disabled')
        return button

    def network_detail_row(self,parent,row,title,value):
        self.label(parent,title,size=12,color=MUTED).grid(row=row,column=0,sticky='nw',padx=(12,18),pady=8)
        self.label(parent,value,size=12,wraplength=360).grid(row=row,column=1,sticky='w',pady=8)
        enabled=value not in ('未分配','未配置','未提供','未检测到','未知','')
        button=self.small_network_copy(parent,title,value,enabled=enabled)
        button.grid(row=row,column=2,sticky='ne',padx=12,pady=5)

    def copy_network_value(self,title,value):
        try:
            self.clipboard_clear()
            self.clipboard_append(value)
            self.net_status.configure(text=f'已复制：{title}')
        except TclError:
            self.net_status.configure(text='剪贴板暂时不可用，请重试。')

    def update_ipv6_diagnostic(self):
        local=self.net_snapshot.get('local')
        if local and self.net_snapshot.get('6_ok') is False:
            addresses,diagnostic=network_info.ipv6_summary(local)
            self.net_public_labels[6].configure(text='外部查询未成功。'+('本机已分配全局 IPv6，请查看下方地址。' if addresses else diagnostic))

    def copy_network_info(self):
        lines=['lzk的大作 · 网络信息',f'公网 IPv4：{self.net_snapshot.get(4,"未查询")}',f'公网 IPv6：{self.net_snapshot.get(6,"未查询")}']
        for version in (4,6):
            data=self.net_snapshot.get(f'geo{version}')
            if data:lines.append(f'IPv{version} 归属地：'+network_info.geo_text(data)+'\n来源：'+data['source'])
        local=self.net_snapshot.get('local')
        if local:
            lines.append('主机名：'+local['hostname'])
            addresses,diagnostic=network_info.ipv6_summary(local)
            lines.append('IPv6 分配状态：'+diagnostic)
            lines.append('本机全局 IPv6（未验证外部可达）：'+(', '.join(addresses) or '未检测到'))
            for adapter in local['adapters']:
                lines.extend(['',adapter.get('name') or '网卡'])
                lines.append('网卡型号：'+(adapter.get('description') or '未提供'))
                lines.append('接口索引：'+str(adapter.get('index','未知')))
                lines.extend(f'{key}：{value}' for key,value in network_info.adapter_details(adapter))
        elif self.net_snapshot.get('local_error'): lines.append('本地读取失败：'+self.net_snapshot['local_error'])
        try:
            self.clipboard_clear()
            self.clipboard_append('\n'.join(lines))
            self.net_status.configure(text='已复制全部网络信息。')
        except TclError:
            self.net_status.configure(text='剪贴板暂时不可用，请重试。')
