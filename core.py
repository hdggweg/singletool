"""Windows operations, separate from the extensible desktop interface."""
import ctypes
import datetime as dt
import ipaddress
import json
import os
import re
from pathlib import Path
import subprocess
import sys
import tempfile
import uuid

IS_WIN = sys.platform == 'win32'
if IS_WIN:
    DATA = Path(os.environ.get('LOCALAPPDATA', str(Path.home()))) / 'UtilityWorkbench'
    HOSTS = Path(os.environ.get('SystemRoot', r'C:\Windows')) / 'System32/drivers/etc/hosts'
else:
    DATA = Path(os.environ.get('XDG_DATA_HOME', str(Path.home() / '.local' / 'share'))) / 'singletool'
    HOSTS = Path('/etc/hosts')
DEFAULT_HOSTS = '# Hosts file reset by singletool\n# 127.0.0.1 localhost\n# ::1 localhost\n'

def get_backup_directory():
    settings = DATA / 'settings.json'
    if not settings.exists():
        return DATA / 'backups'
    try:
        value = json.loads(settings.read_text(encoding='utf-8')).get('backup_directory')
        if value is None:
            return DATA / 'backups'
        folder = Path(value)
        if not folder.is_absolute():
            raise ValueError('备份目录必须是绝对路径')
        return folder
    except (ValueError, TypeError, AttributeError) as exc:
        raise ValueError('备份位置设置无效，请重新选择备份文件夹') from exc

def set_backup_directory(folder):
    folder = Path(folder).expanduser().resolve()
    folder.mkdir(parents=True, exist_ok=True)
    # Verify actual create/write/delete access before saving the preference.
    with tempfile.NamedTemporaryFile(prefix='.workbench-check-', dir=folder) as probe:
        probe.write(b'backup location check')
        probe.flush()
    DATA.mkdir(parents=True, exist_ok=True)
    settings = DATA / 'settings.json'
    temporary = DATA / ('settings-' + uuid.uuid4().hex + '.tmp')
    try:
        temporary.write_text(json.dumps({'backup_directory': str(folder)}, ensure_ascii=False), encoding='utf-8')
        temporary.replace(settings)
    finally:
        temporary.unlink(missing_ok=True)
    return folder

def run(args):
    kwargs = {'capture_output': True}
    if IS_WIN:
        kwargs['creationflags'] = 0x08000000
    result = subprocess.run(args, **kwargs)
    if result.returncode:
        enc = 'mbcs' if IS_WIN else 'utf-8'
        raise RuntimeError(result.stderr.decode(enc, errors='replace').strip() or result.stdout.decode(enc, errors='replace').strip() or f'操作失败 ({result.returncode})')

def schedule(seconds):
    if not 1 <= seconds <= 315360000:
        raise ValueError('关机等待时间必须在 1 秒到 10 年之间')
    if IS_WIN:
        run(['shutdown.exe', '/s', '/t', str(seconds), '/c', 'singletool：计划关机'])
    else:
        mins = max(1, (int(seconds) + 59) // 60)
        run(['shutdown', '-h', f'+{mins}', 'singletool：计划关机'])

def cancel():
    if IS_WIN:
        run(['shutdown.exe', '/a'])
    else:
        run(['shutdown', '-c'])

def target_time(hour, minute, now=None, second=0):
    now = now or dt.datetime.now()
    target = now.replace(hour=hour, minute=minute, second=second, microsecond=0)
    if target <= now:
        target += dt.timedelta(days=1)
    return target

def validate_hosts(content):
    if any((ord(char) < 32 and char not in '\t\r\n') or ord(char) == 127 for char in content):
        raise ValueError('hosts 不能包含空字符或其他控制字符')
    for number, line in enumerate(content.splitlines(), 1):
        line = line.split('#', 1)[0].strip()
        if not line:
            continue
        fields = line.split()
        if len(fields) < 2:
            raise ValueError(f'第 {number} 行需要 IP 地址和域名')
        try:
            ipaddress.ip_address(fields[0])
            if '%' in fields[0]:
                raise ValueError('不支持接口范围')
        except ValueError:
            raise ValueError(f'第 {number} 行 IP 地址无效') from None
        if any('/' in name or ':' in name for name in fields[1:]):
            raise ValueError(f'第 {number} 行请填写域名，不要填写网址或端口')
        for name in fields[1:]:
            # Retain single-label Windows names and underscores used on LANs.
            # International domains must use their ASCII (xn--) representation.
            hostname = name.removesuffix('.')
            if len(hostname) > 253 or not hostname or any(
                not re.fullmatch(r'[A-Za-z0-9_](?:[A-Za-z0-9_-]{0,61}[A-Za-z0-9_])?', part)
                for part in hostname.split('.')
            ):
                raise ValueError(f'第 {number} 行域名无效：{name}；不支持通配符，中文域名请使用 xn-- 格式')


def write_hosts_checked(payload, original):
    """Keep the existing file/ACL and recover its bytes on a failed write."""
    def write_and_verify(stream, value):
        stream.seek(0)
        if stream.write(value) != len(value):
            raise OSError('hosts 未完整写入')
        stream.truncate()
        stream.flush()
        os.fsync(stream.fileno())
        stream.seek(0)
        if stream.read() != value:
            raise OSError('hosts 写入后校验失败')

    # Opening r+b does not truncate the original if opening/writing fails.
    with HOSTS.open('r+b') as stream:
        if stream.read() != original:
            raise RuntimeError('hosts 已被其他程序修改，请重新加载后再试')
        try:
            write_and_verify(stream, payload)
        except Exception as exc:
            try:
                write_and_verify(stream, original)
            except Exception as recovery:
                raise RuntimeError(f'写入失败：{exc}；自动恢复也失败：{recovery}。请使用备份恢复 hosts') from exc
            raise RuntimeError(f'写入失败：{exc}；已自动恢复原始 hosts') from exc

def read_hosts():
    raw = HOSTS.read_bytes()
    encodings = ('utf-8-sig', 'mbcs') if IS_WIN else ('utf-8-sig', 'utf-8', 'latin-1')
    for encoding in encodings:
        try:
            return raw.decode(encoding), raw
        except UnicodeDecodeError:
            pass
    raise ValueError('无法识别 hosts 编码，请先用系统编辑器检查文件')

def prepare_hosts_job(content, expected):
    backups = get_backup_directory()
    backups.mkdir(parents=True, exist_ok=True)
    backup = backups / (dt.datetime.now().strftime('%Y%m%d-%H%M%S-') + uuid.uuid4().hex[:8] + '.hosts')
    # Failure to write a backup stops the operation before any UAC or hosts edit.
    backup.write_bytes(expected)
    DATA.mkdir(parents=True, exist_ok=True)
    job = Path(tempfile.mkdtemp(prefix='hosts-', dir=DATA))
    # Create response and backup as the initiating user: OWNER RIGHTS ACLs on
    # this machine otherwise make files created by the UAC account unreadable.
    (job / 'result.json').write_text('', encoding='utf-8')
    (job / 'request.json').write_text(json.dumps({'content': content, 'expected': expected.hex(), 'backup': str(backup), 'backup_directory': str(backups)}), encoding='utf-8')
    return job

def elevated_write(content, expected):
    """Stage a request; only this helper runs elevated. Detect concurrent edits."""
    if not IS_WIN:
        raise RuntimeError('Linux 下请使用 sudo 运行或通过 pkexec/终端手动编辑 /etc/hosts')
    job = prepare_hosts_job(content, expected)
    if getattr(sys, 'frozen', False):
        executable, args = sys.executable, ['--hosts-worker', str(job)]
    else:
        executable, args = sys.executable, [str(Path(__file__).with_name('app.py')), '--hosts-worker', str(job)]
    shell = ctypes.windll.shell32.ShellExecuteW
    shell.argtypes = [ctypes.c_void_p, ctypes.c_wchar_p, ctypes.c_wchar_p, ctypes.c_wchar_p, ctypes.c_wchar_p, ctypes.c_int]
    shell.restype = ctypes.c_ssize_t
    result = shell(None, 'runas', executable, subprocess.list2cmdline(args), None, 0)
    if result <= 32:
        raise RuntimeError('管理员授权未完成，hosts 未修改')
    return job

def hosts_worker(job):
    job = Path(job)
    result = {}
    try:
        request = json.loads((job / 'request.json').read_text(encoding='utf-8'))
        content = request['content']
        validate_hosts(content)
        raw = HOSTS.read_bytes()
        if raw.hex() != request['expected']:
            raise RuntimeError('hosts 已被其他程序修改，请重新加载后再试')
        if 'backup' in request:
            backup = Path(request['backup'])
            # Use the initiating user's chosen directory, even if UAC runs as
            # another account with different preferences or LOCALAPPDATA.
            directory = Path(request.get('backup_directory', str(DATA / 'backups')))
            if not directory.is_absolute() or backup.parent.resolve() != directory.resolve() or backup.read_bytes() != raw:
                raise RuntimeError('备份校验失败，未修改 hosts')
        else:
            backups = DATA / 'backups'
            backups.mkdir(parents=True, exist_ok=True)
            backup = backups / (uuid.uuid4().hex + '.hosts')
            backup.write_bytes(raw)
        payload = content.replace('\r\n', '\n').replace('\n', '\r\n').encode('utf-8')
        write_hosts_checked(payload, raw)
        result = {'ok': True, 'backup': str(backup)}
        try:
            if IS_WIN:
                run(['ipconfig.exe', '/flushdns'])
            else:
                run(['resolvectl', 'flush-caches'])
        except Exception as exc:
            result['warning'] = f'已保存，但刷新 DNS 失败：{exc}'
    except Exception as exc:
        result = {'ok': False, 'error': str(exc)}
        if 'backup' in locals():
            result['backup'] = str(backup)
            result['error'] += f'\n原文件备份：{backup}'
    # Preserve the original owner and ACL. Reader tolerates a partial JSON write.
    (job / 'result.json').write_text(json.dumps(result), encoding='utf-8')
