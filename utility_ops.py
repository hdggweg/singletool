"""Read-only network operations and non-destructive image/QR tools."""
import base64
import ipaddress
import re
import socket
import subprocess
import sys
from pathlib import Path
from PIL import Image,ImageOps


def powershell(script,timeout=25):
    pre="$ErrorActionPreference='Stop';$ProgressPreference='SilentlyContinue';[Console]::OutputEncoding=[System.Text.UTF8Encoding]::new($false);"
    encoded=base64.b64encode((pre+script).encode('utf-16-le')).decode('ascii')
    result=subprocess.run(['powershell.exe','-NoProfile','-NonInteractive','-EncodedCommand',encoded],capture_output=True,timeout=timeout,creationflags=0x08000000)
    if result.returncode:raise RuntimeError(result.stderr.decode('utf-8-sig',errors='replace').strip() or 'Windows 查询失败')
    return result.stdout.decode('utf-8-sig',errors='replace').strip()


def clean_host(value):
    value=value.strip().removeprefix('[').removesuffix(']')
    if not value or len(value)>253:raise ValueError('请输入 IP 或域名，不要包含网址路径')
    try:
        address=ipaddress.ip_address(value)
        scope=getattr(address,'scope_id',None)
        if scope is not None and not re.fullmatch(r'[0-9]{1,10}',scope):raise ValueError('IPv6 接口范围需使用数字索引')
        return str(address)
    except ValueError:pass
    value=value.encode('idna').decode('ascii')
    if not re.fullmatch(r'[a-zA-Z0-9](?:[a-zA-Z0-9.-]*[a-zA-Z0-9])?',value):raise ValueError('域名格式不正确，请勿包含协议、路径或参数')
    if any(not part or len(part)>63 or part.startswith('-') or part.endswith('-') for part in value.split('.')):raise ValueError('域名格式不正确')
    return value


def diagnose(kind,host,port='443'):
    host=clean_host(host)
    is_win = sys.platform == 'win32'
    if kind=='端口检测':
        number=int(port)
        if not 1<=number<=65535:raise ValueError('端口范围为 1–65535')
        if is_win:
            # Host is strictly restricted to IP/domain characters before script interpolation.
            result=powershell(f"Test-NetConnection -ComputerName '{host}' -Port {number} -InformationLevel Quiet -WarningAction SilentlyContinue",20)
            ok=result.strip().lower()=='true'
        else:
            try:
                with socket.create_connection((host, number), timeout=5):
                    ok = True
            except OSError:
                ok = False
        return f'{host}:{number}\n\n'+('TCP 连接成功' if ok else 'TCP 未连接成功：可能被拦截、超时或目标未监听；不代表整台主机离线。')
    if not is_win and kind != 'Ping':
        try:
            infos = socket.getaddrinfo(host, None)
            addrs = list(dict.fromkeys(info[4][0] for info in infos))
            return f'{kind} · {host}\n\n' + '\n'.join(addrs) + '\n\n退出码：0'
        except OSError as exc:
            return f'{kind} · {host}\n\n解析失败：{exc}\n\n退出码：1'
    if is_win:
        command=['ping.exe','-n','4','-w','1000',host] if kind=='Ping' else ['nslookup.exe','-timeout=3','-retry=1',host]
        result=subprocess.run(command,capture_output=True,timeout=15,creationflags=0x08000000)
        output=(result.stdout+result.stderr).decode('oem',errors='replace').strip()
    else:
        command=['ping','-c','4','-W','1',host]
        result=subprocess.run(command,capture_output=True,timeout=15)
        output=(result.stdout+result.stderr).decode('utf-8',errors='replace').strip()
    return f'{kind} · {host}\n\n{output}\n\n退出码：{result.returncode}'+('\nPing 失败不代表服务一定不可用，目标可能禁用 ICMP。' if kind=='Ping' else '')


def convert_image(source,folder,fmt='JPEG',width=0,height=0,quality=85):
    source=Path(source);folder=Path(folder)
    if width<0 or height<0 or width>20000 or height>20000:raise ValueError('尺寸范围为 0–20000，0 表示不限制')
    if not 1<=quality<=95:raise ValueError('质量范围为 1–95')
    if fmt not in ('JPEG','PNG','WEBP','ICO'):raise ValueError('不支持的格式')
    with Image.open(source) as original:
        if getattr(original,'n_frames',1)>1:raise ValueError('暂不处理动画图片，以免丢失帧')
        # Pillow decodes 16-bit RGB(A) PNG as 8-bit RGB(A). Reject it before
        # decoding rather than silently advertising a lossless conversion.
        if original.format=='PNG':
            with source.open('rb') as stream:header=stream.read(26)
            if len(header)>=26 and header[24]==16 and header[25]!=0:
                raise ValueError('暂不支持 16 位彩色 PNG，请使用支持高位深彩色的图片软件处理')
        if original.format=='TIFF':
            depths=original.tag_v2.get(258,(8,))
            if isinstance(depths,int):depths=(depths,)
            if max(depths)>8 and not original.mode.startswith('I;16'):
                raise ValueError('暂不支持此高位深 TIFF，请先转换为 16 位灰度或 8 位图片')
        image=ImageOps.exif_transpose(original)
        if image.mode.startswith('I;16') or (image.mode=='I' and original.format=='PNG'):
            # Convert byte order through integer mode; direct I;16B -> I;16
            # conversion in Pillow can pass through 8-bit and clip the data.
            image=image.convert('I').convert('I;16')
            if fmt!='PNG':
                if image.info.get('transparency') is not None:
                    raise ValueError('16 位透明灰度图请使用 PNG 输出，以保留透明信息')
                # Convert the full 0..65535 range, instead of clipping at 255.
                image=image.convert('I').point(lambda value:value/257).convert('L').convert('RGBA')
        elif image.mode in ('I','F'):
            raise ValueError('暂不支持此整数或浮点图像，请先转换为 16 位灰度或 8 位图片')
        elif fmt!='PNG' or image.mode not in ('1','L','LA','P','RGB','RGBA'):
            image=image.convert('RGBA')
    if width or height:image.thumbnail((width or image.width,height or image.height),Image.Resampling.LANCZOS)
    if fmt=='JPEG':
        opaque=Image.new('RGB',image.size,'white');opaque.paste(image,mask=image.getchannel('A'));image=opaque
    if fmt=='ICO':
        side=min(256,width or 256,height or 256,max(image.size))
        image.thumbnail((side,side),Image.Resampling.LANCZOS)
        square=Image.new('RGBA',(side,side),(0,0,0,0))
        square.paste(image,((side-image.width)//2,(side-image.height)//2))
        image=square
    folder.mkdir(parents=True,exist_ok=True)
    extension={'JPEG':'.jpg','PNG':'.png','WEBP':'.webp','ICO':'.ico'}[fmt]
    index=1
    while True:
        target=folder/(source.stem+f'_processed{index if index>1 else ""}'+extension)
        try:stream=target.open('xb');break
        except FileExistsError:index+=1
    try:
        with stream:
            options={'quality':quality} if fmt in ('JPEG','WEBP') else {}
            if fmt=='PNG':options['optimize']=True
            if fmt=='ICO':
                sides=[value for value in (16,24,32,48,64,128,256) if value<=side]
                if side not in sides:sides.append(side)
                options['sizes']=[(value,value) for value in sides]
            image.save(stream,format=fmt,**options)
    except Exception:
        target.unlink(missing_ok=True);raise
    return target,image.size,source.stat().st_size,target.stat().st_size


def make_qr(text):
    import qrcode
    if not text.strip():raise ValueError('请先输入文字或链接')
    if len(text.encode('utf-8'))>1800:raise ValueError('内容过长，请控制在 1800 个 UTF-8 字节内')
    qr=qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_M,box_size=8,border=4)
    qr.add_data(text);qr.make(fit=True)
    return qr.make_image(fill_color='black',back_color='white').convert('RGB')


def read_qr(path):
    import zxingcpp
    with Image.open(path) as image:
        result=zxingcpp.read_barcodes(ImageOps.exif_transpose(image).convert('RGB'),formats=zxingcpp.BarcodeFormat.QRCode)
    values=[item.text for item in result if item.valid]
    if not values:raise ValueError('未识别到二维码，请使用清晰、完整的图片')
    return '\n\n'.join(values)
