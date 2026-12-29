"""Read-only Windows adapter inventory and independent public-IP lookups."""
import base64
import ipaddress
import json
import socket
import sys
import time
import threading
import urllib.parse
import subprocess
import urllib.request

SCRIPT = r'''
$ErrorActionPreference = 'Stop'
[Console]::OutputEncoding = [System.Text.UTF8Encoding]::new($false)
$devices = @(Get-CimInstance Win32_NetworkAdapter)
$rows = @(foreach ($c in Get-CimInstance Win32_NetworkAdapterConfiguration) {
  $a = $devices | Where-Object { $_.InterfaceIndex -eq $c.InterfaceIndex } | Select-Object -First 1
  if (-not $c.IPEnabled -and -not $a.PhysicalAdapter) { continue }
  [PSCustomObject]@{
    name = $(if ($a.NetConnectionID) { $a.NetConnectionID } else { $c.Description })
    description = $c.Description
    index = $c.InterfaceIndex
    status = $a.NetConnectionStatus
    enabled = [bool]$c.IPEnabled
    ips = @($c.IPAddress)
    subnets = @($c.IPSubnet)
    gateways = @($c.DefaultIPGateway)
    dns = @($c.DNSServerSearchOrder)
    mac = $c.MACAddress
    dhcp = [bool]$c.DHCPEnabled
    dhcp_server = $c.DHCPServer
    speed = $a.Speed
  }
})
ConvertTo-Json -InputObject $rows -Depth 5 -Compress
'''

def as_list(value):
    return [str(v) for v in (value if isinstance(value,list) else [value]) if v is not None and str(v)]

def normalize_adapters(raw):
    if isinstance(raw,dict): raw = [raw]
    if not isinstance(raw,list): raise ValueError('网卡信息格式异常')
    rows = []
    for entry in raw:
        item = dict(entry)
        for field in ('ips','subnets','gateways','dns'): item[field] = as_list(item.get(field))
        item['ipv4'], item['ipv6'] = [], []
        for address in item['ips']:
            try:
                family = ipaddress.ip_address(address.split('%')[0]).version
                item['ipv4' if family==4 else 'ipv6'].append(address)
            except ValueError: pass
        rows.append(item)
    return sorted(rows,key=lambda r: (not bool(r.get('enabled')),str(r.get('name',''))))

def _posix_local_info():
    import psutil
    from pathlib import Path
    dns = []
    try:
        for line in Path('/etc/resolv.conf').read_text(encoding='utf-8', errors='ignore').splitlines():
            parts = line.strip().split()
            if len(parts) >= 2 and parts[0] == 'nameserver':
                dns.append(parts[1])
    except OSError:
        pass
    gateways = {}
    try:
        out = subprocess.check_output(['ip', 'route', 'show', 'default'], stderr=subprocess.DEVNULL, text=True, timeout=5)
        for line in out.splitlines():
            tokens = line.split()
            if 'via' in tokens and 'dev' in tokens:
                gw = tokens[tokens.index('via') + 1]
                dev = tokens[tokens.index('dev') + 1]
                gateways.setdefault(dev, []).append(gw)
    except Exception:
        pass
    stats = psutil.net_if_stats()
    rows = []
    for idx, (name, addrs) in enumerate(psutil.net_if_addrs().items(), 1):
        ips, subnets, mac = [], [], ''
        for addr in addrs:
            fam = getattr(addr, 'family', None)
            if fam in (socket.AF_INET, socket.AF_INET6):
                ips.append(addr.address)
                if addr.netmask:
                    subnets.append(addr.netmask)
            elif getattr(socket, 'AF_PACKET', None) and fam == socket.AF_PACKET:
                mac = addr.address
        st = stats.get(name)
        is_up = bool(st.isup) if st else False
        rows.append({
            'name': name,
            'description': name,
            'index': idx,
            'status': 2 if is_up else 7,
            'enabled': is_up and bool(ips),
            'ips': ips,
            'subnets': subnets,
            'gateways': gateways.get(name, []),
            'dns': dns if gateways.get(name) else [],
            'mac': mac,
            'dhcp': False,
            'dhcp_server': '',
            'speed': (st.speed * 1_000_000) if (st and st.speed > 0) else 0,
        })
    return {'hostname': socket.gethostname(), 'adapters': normalize_adapters(rows)}

def local_info():
    if sys.platform != 'win32':
        return _posix_local_info()
    encoded = base64.b64encode(SCRIPT.encode('utf-16-le')).decode('ascii')
    result = subprocess.run(['powershell.exe','-NoLogo','-NoProfile','-NonInteractive','-EncodedCommand',encoded],
        capture_output=True,timeout=25,creationflags=0x08000000)
    if result.returncode: raise RuntimeError('Windows 未能读取网卡配置，请稍后重试（系统 CIM 服务可能不可用）')
    return {'hostname': socket.gethostname(), 'adapters': normalize_adapters(json.loads(result.stdout.decode('utf-8-sig')))}

PUBLIC_IP_SERVICES = {
    4: [('IPIP', 'https://myip.ipip.net/json'),
        ('公云', 'https://ip.3322.net'), ('花生壳', 'https://ddns.oray.com/checkip'),
        ('ipify IPv4', 'https://api.ipify.org?format=json')],
    6: [('ipify IPv6', 'https://api6.ipify.org?format=json'),
        ('ident.me IPv6', 'https://6.ident.me/'),
        ('icanhazip IPv6', 'https://ipv6.icanhazip.com/')],
}

class PublicIPLookupError(RuntimeError):
    pass

def parse_public_ip(body,version):
    text=body.decode('utf-8-sig').strip()
    if text.startswith('{'):
        payload=json.loads(text)
        value=payload.get('ip')
        if not value and isinstance(payload.get('data'),dict):value=payload['data'].get('ip')
    else:
        value=text
    address=ipaddress.ip_address(value)
    if address.version!=version:raise ValueError('地址类型不符')
    if not address.is_global:raise ValueError('服务返回了非公网地址')
    return str(address)

def public_ip(version):
    if version not in PUBLIC_IP_SERVICES:raise ValueError('仅支持 IPv4 或 IPv6')
    # Query the real local Internet egress; stale Windows HTTP proxies must not
    # prevent domestic endpoints from working. VPN/TUN routing still applies.
    opener=urllib.request.build_opener(urllib.request.ProxyHandler({}))
    failures=[]
    for name,url in PUBLIC_IP_SERVICES[version]:
        request=urllib.request.Request(url,headers={'User-Agent':'LzkMasterpiece/1.8','Cache-Control':'no-cache'})
        try:
            with opener.open(request,timeout=4) as response:
                if response.status!=200:raise ValueError('服务响应异常')
                body=response.read(4096)
                value=parse_public_ip(body,version)
                if name=='IPIP':
                    try:remember_geo(value,parse_geo(json.loads(body.decode('utf-8-sig')),'IPIP',value))
                    except (ValueError,TypeError,AttributeError):pass
                return value
        except Exception as exc:
            failures.append(name+':'+type(exc).__name__)
    hint='请检查本机 IPv6 接入及网络连接' if version==6 else '请检查网络连接，或稍后重试'
    raise PublicIPLookupError(f'IPv{version} 查询未成功（已尝试 {len(failures)} 个服务），{hint}')

def adapter_details(adapter):
    statuses = {0:'未连接',1:'正在连接',2:'已连接',4:'硬件不存在',5:'硬件已禁用',7:'网线已断开'}
    speed = adapter.get('speed')
    try: speed_text = f'{int(speed)/1_000_000:g} Mbps' if int(speed)>0 else '未知'
    except (TypeError,ValueError): speed_text = '未知'
    return [
        ('连接状态',statuses.get(adapter.get('status'),'未知')),
        ('IPv4', '\n'.join(adapter['ipv4']) or '未分配'),
        ('IPv6', '\n'.join(adapter['ipv6']) or '未分配'),
        ('子网掩码 / 前缀', ' / '.join(adapter['subnets']) or '未提供'),
        ('默认网关', '\n'.join(adapter['gateways']) or '未配置'),
        ('DNS 服务器', '\n'.join(adapter['dns']) or '未配置'),
        ('MAC 地址',adapter.get('mac') or '未提供'),
        ('DHCP', ('自动获取' if adapter.get('dhcp') else '未启用') + (f' · {adapter["dhcp_server"]}' if adapter.get('dhcp_server') else '')),
        ('链路速率',speed_text),
    ]

def ipv6_summary(local):
    """Global interface addresses are candidates, not proof of external reachability."""
    global_addresses=[]
    link_local=0
    private=0
    for adapter in local.get('adapters',[]):
        if not adapter.get('enabled'):continue
        for value in adapter.get('ipv6',[]):
            try:address=ipaddress.IPv6Address(value.split('%')[0])
            except ValueError:continue
            if address.is_global:
                if str(address) not in global_addresses:global_addresses.append(str(address))
            elif address.is_link_local:link_local+=1
            elif address.is_private:private+=1
    if global_addresses:
        message='已分配全局 IPv6 地址；是否能访问外网仍需外部验证'
    elif link_local:
        message='仅检测到链路本地 IPv6，未检测到全局地址；请检查路由器及宽带 IPv6 设置'
    elif private:
        message='仅检测到非全局 IPv6，未检测到全局地址'
    else:
        message='未检测到已启用网卡的 IPv6 地址'
    return global_addresses,message


_GEO_CACHE={}
_GEO_LOCK=threading.Lock()

def parse_geo(payload,source,ip):
    expected=ipaddress.ip_address(ip)
    if source=='IPIP':
        data=payload.get('data',{})
        actual=data.get('ip')
        location=data.get('location')
        if not isinstance(location,list) or not location:raise ValueError('未提供归属地')
        parts=[str(value).strip() if value else '' for value in location]+['']*5
        country,region,city,isp=parts[0],parts[1],parts[2],parts[4]
    else:
        actual=payload.get('ip') or payload.get('ipAddress')
        country=payload.get('country') or payload.get('countryName')
        region=payload.get('region') or payload.get('regionName')
        city=payload.get('city') or payload.get('cityName')
        isp=payload.get('isp') or payload.get('asnOrganization') or payload.get('organization')
    if ipaddress.ip_address(actual)!=expected:raise ValueError('归属地响应与目标 IP 不匹配')
    if not country:raise ValueError('未提供国家信息')
    return {'country':str(country),'region':str(region or ''),'city':str(city or ''),'isp':str(isp or ''),'source':source}

def remember_geo(ip,data):
    with _GEO_LOCK:
        if len(_GEO_CACHE)>=64:_GEO_CACHE.clear()
        _GEO_CACHE[ip]=(time.monotonic()+600,dict(data))

def lookup_geo(ip):
    address=ipaddress.ip_address(ip)
    if not address.is_global:raise ValueError('仅查询公网 IP 归属地')
    ip=str(address)
    with _GEO_LOCK:
        cached=_GEO_CACHE.get(ip)
        if cached and cached[0]>time.monotonic():return dict(cached[1])
    escaped=urllib.parse.quote(ip,safe=':')
    endpoints=[]
    # Reuse domestic egress-location data only when its reported IP matches.
    if address.version==4:endpoints.append(('IPIP','https://myip.ipip.net/json'))
    endpoints += [('IP.SB','https://api.ip.sb/geoip/'+escaped),('FreeIPAPI','https://free.freeipapi.com/api/v1/json/'+escaped)]
    opener=urllib.request.build_opener(urllib.request.ProxyHandler({}))
    for source,url in endpoints:
        try:
            request=urllib.request.Request(url,headers={'User-Agent':'LzkMasterpiece/1.8','Cache-Control':'no-cache'})
            with opener.open(request,timeout=4) as response:
                if response.status!=200:raise ValueError('归属地服务响应异常')
                data=parse_geo(json.loads(response.read(16384).decode('utf-8-sig')),source,ip)
            remember_geo(ip,data)
            return data
        except Exception:continue
    raise RuntimeError('归属地暂不可用，IP 地址仍有效，请稍后刷新')

def geo_text(data):
    place=' / '.join(dict.fromkeys(value for value in [data['country'],data['region'],data['city']] if value))
    if not data['city']:place+='（城市未提供）'
    return place+('\n运营商：'+data['isp'] if data['isp'] else '')
