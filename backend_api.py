"""Thread-safe Python backend bridge for the Apple-inspired WebView2 desktop UI."""
import base64
import csv
import ctypes
import datetime as dt
import io
import json
import math
import os
import queue
import subprocess
import sys
import threading
import time
import webbrowser
try:
    import winsound
except ImportError:
    winsound = None
from pathlib import Path
import webview

import core
import network_info
import network_speed
import theme
import utility_ops as ops
from lottery import (
    Lottery,
    NumberLottery,
    RollingDraw,
    WheelLottery,
    format_draw_number,
    parse_import_names,
    parse_names,
    parse_wheel_text,
)
from network_clock import NetworkClock
from pomodoro import Pomodoro
from recent_tools import read_recent, visit_recent, write_recent
from search_utils import rank_records
from shortcuts import CHECKED, SHORTCUTS, SOURCE
from system_monitor import SystemMonitor
from timing import CITIES, Countdown, Stopwatch, city_time, duration_text

APP_VERSION = 'v1.4.0'

TOOLS = [
    ('系统工具', '定时关机', '按时间或倒计时安排关机', 'shutdown_page'),
    ('系统工具', '性能负载', 'CPU 内存 显卡 GPU 磁盘 硬盘 温度 进程 性能 负载 监控 硬件 performance monitor', 'perf_page'),
    ('系统工具', '快捷键查询', 'Windows 11 快捷键 按键组合 热键 截图 复制 粘贴 shortcut hotkey', 'shortcuts_page'),
    ('网络工具', 'Hosts 管理', '编辑、清空与恢复系统域名映射', 'hosts_page'),
    ('网络工具', '网络测速', '下载、上传速度和 HTTP 延迟', 'speed_page'),
    ('网络工具', '网络信息', 'IP 公网 局域网 内网 IPv4 IPv6 网关 DNS MAC DHCP 网卡 地址 归属地 国家 省份 城市 运营商 geo location network ip address gateway', 'network_info_page'),
    ('网络工具', '网络诊断', 'Ping DNS 域名解析 TCP 端口 连通性 测试 diagnostic', 'diagnostic_page'),
    ('图片工具', '图片工具箱', '压缩 格式转换 批量 缩放 改尺寸 JPEG PNG WebP ICO 图标 image resize convert', 'image_tools_page'),
    ('图片工具', '二维码工具', '生成 识别 扫码 二维码 QR code 图片 转文字', 'qr_page'),
    ('时间工具', '时间工具', '番茄钟 专注 工作 休息 pomodoro tomato focus 动态时钟 模拟时钟 指针 表盘 扫秒 世界时钟 城市 时区 秒表 分段 倒计时 计时器 提醒 analog clock stopwatch timer', 'time_page'),
    ('日常工具', '随机抽奖', '名单 数字 号码 轮盘 转盘 比例 权重 奖券 婚礼 抽签 抽人 随机选择 抽奖 中奖 摇号 random lottery raffle draw number wheel roulette', 'lottery_page'),
]


class WorkbenchApi:
    def __init__(self, on_theme_applied=None):
        self._window = None
        self._hwnd = None
        self._on_theme_applied = on_theme_applied
        self.force_close = False

        # Persistence paths
        self.theme_path = core.DATA / 'theme.json'
        self.lang_path = core.DATA / 'language.json'
        self.prefs_path = core.DATA / 'prefs.json'
        self.lottery_draft_path = core.DATA / 'lottery-draft.json'
        self.recent_path = core.DATA / 'recent-tools.json'
        self._sys_monitor = None
        self._sys_monitor_lock = threading.Lock()
        self.recent_tools = read_recent(self.recent_path, {t[3] for t in TOOLS})
        self.recent_save_error = False

        # Shutdown state
        self.deadline = None

        # Hosts state
        self.hosts_original = None
        self.hosts_dirty = False
        self.hosts_busy = False
        self.hosts_job = None
        self.hosts_job_started = 0.0

        # Speedtest state
        self.speed_running = False
        self.speed_stop_event = None
        self.speed_queue = queue.Queue()

        # Network info state
        self.net_loading = False
        self.net_pending = 0
        self.net_events = queue.Queue()
        self.net_snapshot = {}
        self.net_online_enabled = True

        # Diagnostic state
        self.diag_running = False
        self.diag_result = None

        # Image toolbox state
        self.image_inputs = []
        self.image_output_dir = Path.home() / 'Pictures' / 'singletool'
        self.image_running = False
        self.image_result = None

        # QR state
        self.qr_image = None
        self.qr_busy = False

        # Time tools state
        self.network_clock = NetworkClock()
        self.stopwatch = Stopwatch()
        self.countdown = Countdown()
        self.pomo = Pomodoro()

        # Lottery state
        self.lottery = Lottery()
        self.number_lottery = NumberLottery()
        self.wheel_lottery = WheelLottery()
        self.lottery_roll = RollingDraw()
        self.lottery_active_mode = '名单抽奖'
        self.lottery_roll_end = 100
        self.lottery_pad_zero = False
        self.lottery_current_event = '幸运抽奖'
        self.lottery_current_prize = '三等奖'
        self.lottery_wheel_items = []
        self.lottery_wheel_target_idx = None
        self.lottery_wheel_target_name = None
        self.lottery_all_history = []
        self.lottery_presets = [
            {'name': '三等奖', 'count': 5, 'drawn': 0},
            {'name': '二等奖', 'count': 3, 'drawn': 0},
            {'name': '一等奖', 'count': 1, 'drawn': 0},
        ]

    def attach_window(self, window, hwnd=None):
        self._window = window
        self._hwnd = hwnd

    def has_blocking_tasks(self):
        return bool(self.hosts_busy or self.diag_running or self.image_running or self.qr_busy)

    def close_guard_reason(self):
        if self.hosts_busy:
            return {'block': True, 'title': '操作进行中', 'message': '正在等待 hosts 写入结果，请稍后关闭。'}
        if self.diag_running or self.image_running or self.qr_busy:
            return {'block': True, 'title': '后台任务进行中', 'message': '正在处理文件或执行查询，请等待完成后退出。'}
        reasons = []
        if self.hosts_dirty:
            reasons.append('尚未保存的 hosts 编辑内容将会丢失。')
        if (
            self.stopwatch.elapsed > 0
            or self.countdown.remaining > 0
            or self.pomo.phase_started
            or self.pomo.completed
            or self.pomo.focus_credit
        ):
            reasons.append('退出后计时将停止，秒表和番茄钟记录会清除，倒计时也无法提醒。')
        if reasons:
            return {'block': False, 'title': '确认退出 singletool', 'message': '\n'.join(reasons)}
        return None

    def confirm_force_close(self):
        self.force_close = True
        if self.speed_running and self.speed_stop_event is not None:
            self.speed_stop_event.set()
        if self.lottery_roll.busy:
            self.lottery_roll.cancel()
        if self._window is not None:
            threading.Timer(0.05, self._window.destroy).start()
        return {'ok': True}

    # ---------------- App Bootstrap & Shell ----------------
    def bootstrap(self):
        threading.Thread(target=self._ensure_sys_monitor, daemon=True).start()
        tools_payload = [
            {'category': cat, 'name': name, 'description': desc, 'builder': builder}
            for cat, name, desc, builder in TOOLS
        ]
        themes_payload = [theme.THEMES[k] for k in theme.THEME_ORDER]
        categories = ['全部分类'] + list(dict.fromkeys(r['category'] for r in SHORTCUTS))
        return {
            'version': APP_VERSION,
            'tools': tools_payload,
            'themes': themes_payload,
            'theme_order': list(theme.THEME_ORDER),
            'current_theme': theme.current_name(),
            'language': self._load_language(),
            'hidden_tools': self._load_hidden_tools(),
            'close_to_tray': self.get_close_to_tray(),
            'last_tool': self._resolve_last_tool(),
            'lottery_draft': self.lottery_load_draft(),
            'recent_tools': list(self.recent_tools),
            'recent_save_error': self.recent_save_error,
            'shortcut_categories': categories,
            'shortcuts_total': len(SHORTCUTS),
            'shortcuts_checked': CHECKED,
            'shortcuts_source': SOURCE,
            'speed_profiles': list(network_speed.PROFILES.keys()),
            'cities': list(CITIES.keys()),
            'hosts_path': str(core.HOSTS),
            'image_output_dir': str(self.image_output_dir),
            'lottery_presets': self.lottery_presets,
        }

    SUPPORTED_LANGUAGES = ('zh-CN', 'zh-TW', 'ko', 'ja', 'en', 'fr', 'es', 'de', 'pt')

    def _load_language(self):
        try:
            data = json.loads(self.lang_path.read_text(encoding='utf-8'))
            code = data.get('language', 'zh-CN') if isinstance(data, dict) else 'zh-CN'
            return code if code in self.SUPPORTED_LANGUAGES else 'zh-CN'
        except (OSError, ValueError, TypeError):
            return 'zh-CN'

    def _read_prefs(self):
        try:
            data = json.loads(self.prefs_path.read_text(encoding='utf-8'))
            return data if isinstance(data, dict) else {}
        except (OSError, ValueError, TypeError):
            return {}

    def _write_prefs(self, updates):
        data = self._read_prefs()
        data.update(updates)
        self.prefs_path.parent.mkdir(parents=True, exist_ok=True)
        self.prefs_path.write_text(json.dumps(data, ensure_ascii=False), encoding='utf-8')

    def get_close_to_tray(self):
        return bool(self._read_prefs().get('close_to_tray', True))

    def set_close_to_tray(self, enabled):
        val = bool(enabled)
        try:
            self._write_prefs({'close_to_tray': val})
            return {'ok': True, 'close_to_tray': val}
        except OSError as exc:
            return {'ok': False, 'error': str(exc)}

    def consume_tray_tip(self):
        data = self._read_prefs()
        if data.get('tray_tip_shown'):
            return False
        try:
            self._write_prefs({'tray_tip_shown': True})
        except OSError:
            pass
        return True

    def _load_hidden_tools(self):
        valid = {t[3] for t in TOOLS}
        raw = self._read_prefs().get('hidden_tools', [])
        if not isinstance(raw, list):
            return []
        hidden = [b for b in raw if isinstance(b, str) and b in valid]
        return hidden if len(hidden) < len(valid) else []

    def save_hidden_tools(self, builders):
        valid = {t[3] for t in TOOLS}
        if not isinstance(builders, list):
            return {'ok': False, 'error': '参数格式无效'}
        hidden = [b for b in dict.fromkeys(builders) if isinstance(b, str) and b in valid]
        if len(hidden) >= len(valid):
            return {'ok': False, 'error': '至少保留 1 个可见工具'}
        try:
            self._write_prefs({'hidden_tools': hidden})
        except OSError as exc:
            return {'ok': False, 'error': str(exc)}
        return {'ok': True, 'hidden_tools': hidden}

    def _resolve_last_tool(self):
        hidden = set(self._load_hidden_tools())
        for b in self.recent_tools:
            if b not in hidden:
                return b
        # Default landing page: performance monitor (or first visible tool) instead of low-frequency shutdown.
        if 'perf_page' not in hidden:
            return 'perf_page'
        for _, _, _, b in TOOLS:
            if b not in hidden:
                return b
        return 'shutdown_page'

    def lottery_load_draft(self):
        try:
            data = json.loads(self.lottery_draft_path.read_text(encoding='utf-8'))
            return data if isinstance(data, dict) else {}
        except (OSError, ValueError, TypeError):
            return {}

    def lottery_save_draft(self, draft):
        if not isinstance(draft, dict):
            return {'ok': False, 'error': '草稿格式无效'}
        safe = {
            'mode': str(draft.get('mode', '名单抽奖')),
            'names_text': str(draft.get('names_text', ''))[:200000],
            'start': str(draft.get('start', '1'))[:20],
            'end': str(draft.get('end', '100'))[:20],
            'count': str(draft.get('count', '1'))[:10],
            'event': str(draft.get('event', ''))[:80],
            'prize': str(draft.get('prize', ''))[:80],
            'wheel_rows': draft.get('wheel_rows', [])[:200] if isinstance(draft.get('wheel_rows'), list) else [],
        }
        try:
            self.lottery_draft_path.parent.mkdir(parents=True, exist_ok=True)
            self.lottery_draft_path.write_text(json.dumps(safe, ensure_ascii=False), encoding='utf-8')
        except OSError as exc:
            return {'ok': False, 'error': str(exc)}
        return {'ok': True}

    @staticmethod
    def _version_tuple(tag):
        import re
        nums = [int(x) for x in re.findall(r'\d+', str(tag or ''))[:4]]
        return tuple(nums + [0] * (4 - len(nums)))

    def check_update(self):
        import urllib.request
        url = 'https://api.github.com/repos/hdggweg/singletool/releases/latest'
        req = urllib.request.Request(url, headers={'User-Agent': 'singletool-update-checker/1.0', 'Accept': 'application/vnd.github+json'})
        try:
            with urllib.request.urlopen(req, timeout=6) as resp:
                data = json.loads(resp.read().decode('utf-8'))
            latest = str(data.get('tag_name', '')).strip()
            html_url = str(data.get('html_url', 'https://github.com/hdggweg/singletool/releases/latest'))
            body = str(data.get('body', '') or '').strip()
            notes = body[:320] + ('…' if len(body) > 320 else '')
            has_update = bool(latest) and (self._version_tuple(latest) > self._version_tuple(APP_VERSION))
            return {
                'ok': True,
                'current': APP_VERSION,
                'latest': latest or APP_VERSION,
                'has_update': has_update,
                'url': html_url,
                'notes': notes,
            }
        except Exception as exc:
            return {'ok': False, 'current': APP_VERSION, 'error': str(exc)}

    def set_language(self, code):
        lang = code if code in self.SUPPORTED_LANGUAGES else 'zh-CN'
        try:
            self.lang_path.parent.mkdir(parents=True, exist_ok=True)
            self.lang_path.write_text(json.dumps({'language': lang}, ensure_ascii=False), encoding='utf-8')
        except OSError:
            pass
        return {'ok': True, 'language': lang}

    def select_theme(self, name):
        _, new_t = theme.set_theme(name)
        theme.save_theme_name(self.theme_path, theme.current_name())
        if self._on_theme_applied:
            try:
                self._on_theme_applied(new_t)
            except Exception:
                pass
        return {'ok': True, 'theme': new_t}

    def search_tools(self, query):
        q = (query or '').strip()
        records = [
            {
                'category': cat,
                'name': name,
                'description': desc,
                'builder': builder,
                'aliases': (
                    ['shutdown 关机 电源']
                    if builder == 'shutdown_page'
                    else ['域名映射 hosts host 备份']
                    if builder == 'hosts_page'
                    else ['speedtest 网速 测速']
                    if builder == 'speed_page'
                    else []
                ),
            }
            for cat, name, desc, builder in TOOLS
        ]
        matched = rank_records(records, q)
        suggested_time_tab = None
        if q:
            tabs = rank_records(
                [
                    {'name': '动态时钟', 'aliases': ['模拟时钟 指针 表盘 扫秒 analog']},
                    {'name': '世界时钟', 'aliases': ['clock 世界 城市 时区']},
                    {'name': '秒表', 'aliases': ['stopwatch 分段']},
                    {'name': '倒计时', 'aliases': ['timer 计时器 提醒']},
                    {'name': '番茄钟', 'aliases': ['专注 工作 休息 pomodoro tomato focus']},
                ],
                q,
            )
            if tabs:
                suggested_time_tab = tabs[0]['name']
        return {'builders': [r['builder'] for r in matched], 'suggested_time_tab': suggested_time_tab}

    def visit_tool(self, builder):
        valid = {t[3] for t in TOOLS}
        if builder not in valid:
            return {'recent_tools': self.recent_tools, 'save_error': self.recent_save_error}
        if builder != 'lottery_page' and self.lottery_roll.busy:
            self.lottery_roll.cancel()
        updated = visit_recent(self.recent_tools, builder)
        if updated != self.recent_tools:
            self.recent_tools = updated
            try:
                write_recent(self.recent_path, self.recent_tools)
                self.recent_save_error = False
            except OSError:
                self.recent_save_error = True
        return {'recent_tools': list(self.recent_tools), 'save_error': self.recent_save_error}

    def clear_recent_tools(self):
        self.recent_tools = []
        try:
            write_recent(self.recent_path, self.recent_tools)
            self.recent_save_error = False
        except OSError:
            self.recent_save_error = True
        return {'recent_tools': [], 'save_error': self.recent_save_error}

    def toggle_fullscreen(self):
        if self._window is not None:
            self._window.toggle_fullscreen()
        return {'ok': True}

    def open_external(self, url):
        if isinstance(url, str) and url.startswith(('https://', 'http://')):
            webbrowser.open(url)
        return {'ok': True}

    def beep(self):
        try:
            if winsound is not None:
                winsound.MessageBeep(winsound.MB_OK)
        except Exception:
            pass
        return {'ok': True}

    # ---------------- 1. Shutdown ----------------
    def _parse_shutdown_inputs(self, mode, at_str, h_str, m_str, s_str, now=None):
        now = now or dt.datetime.now()
        if mode == 'delay':
            raw = [str(h_str or '').strip(), str(m_str or '').strip(), str(s_str or '').strip()]
            if not any(raw):
                raise ValueError('请填写倒计时关机时长')
            try:
                h, m, s = (int(item) if item else 0 for item in raw)
            except ValueError:
                raise ValueError('小时、分钟和秒必须是有效整数') from None
            if h < 0 or not 0 <= m <= 59 or not 0 <= s <= 59:
                raise ValueError('小时不能小于 0，分钟和秒应在 0–59 之间')
            seconds = h * 3600 + m * 60 + s
            if not 1 <= seconds <= 315360000:
                raise ValueError('请设置大于 0 且不超过 10 年的时间')
            target = now + dt.timedelta(seconds=seconds)
            return target, seconds
        parsed = dt.datetime.strptime(str(at_str or '23:00:00').strip(), '%H:%M:%S')
        target = core.target_time(parsed.hour, parsed.minute, now, second=parsed.second)
        seconds = math.ceil((target - now).total_seconds())
        return target, seconds

    def shutdown_preview(self, mode, at_str, h_str, m_str, s_str):
        now = dt.datetime.now()
        try:
            target, seconds = self._parse_shutdown_inputs(mode, at_str, h_str, m_str, s_str, now)
            days = (target.date() - now.date()).days
            day_label = '今天' if days == 0 else ('明天' if days == 1 else f'{target:%Y-%m-%d}')
            hint = f'预计于 {day_label} {target:%H:%M:%S} 关机（约 {duration_text(seconds)} 后）'
            ok = True
        except Exception as exc:
            hint = str(exc)
            target = None
            ok = False
        status = None
        if self.deadline:
            rem = max(0, math.ceil((self.deadline - now).total_seconds()))
            status = (
                f'本次安排：{self.deadline:%Y-%m-%d %H:%M:%S}  ·  剩余 {rem // 3600:02}:{rem // 60 % 60:02}:{rem % 60:02}\n'
                '此处为本地倒计时，其他程序取消或更改计划后不会同步。'
            )
        return {
            'ok': ok,
            'hint': hint,
            'target_str': f'{target:%Y-%m-%d %H:%M:%S}' if target else '',
            'active_status': status,
        }

    def shutdown_execute(self, mode, at_str, h_str, m_str, s_str, confirmed_target=''):
        try:
            now = dt.datetime.now()
            if mode == 'at' and confirmed_target:
                target = dt.datetime.strptime(confirmed_target, '%Y-%m-%d %H:%M:%S')
                seconds = math.ceil((target - now).total_seconds())
                if seconds <= 0:
                    raise ValueError('所选关机时间已过，请重新创建计划')
            else:
                _, seconds = self._parse_shutdown_inputs(mode, at_str, h_str, m_str, s_str, now)
                target = dt.datetime.now() + dt.timedelta(seconds=seconds)
            core.schedule(seconds)
            self.deadline = target
            rem = max(0, math.ceil((self.deadline - dt.datetime.now()).total_seconds()))
            return {
                'ok': True,
                'status': f'本次安排：{self.deadline:%Y-%m-%d %H:%M:%S}  ·  剩余 {rem // 3600:02}:{rem // 60 % 60:02}:{rem % 60:02}\n此处为本地倒计时，其他程序取消或更改计划后不会同步。',
            }
        except Exception as exc:
            return {'ok': False, 'error': str(exc)}

    def shutdown_cancel(self):
        try:
            core.cancel()
            self.deadline = None
            return {'ok': True, 'status': '系统关机计划已取消'}
        except Exception as exc:
            return {'ok': False, 'error': str(exc)}

    # ---------------- 2. Shortcuts ----------------
    def search_shortcuts(self, query='', category='全部分类'):
        cat = category or '全部分类'
        records = [r for r in SHORTCUTS if cat == '全部分类' or r['category'] == cat]
        q = (query or '').strip()
        results = rank_records(records, q) if q else records
        return {'total': len(SHORTCUTS), 'count': len(results), 'items': results}

    # ---------------- 3. Hosts ----------------
    def _backup_dir_text(self):
        try:
            return str(core.get_backup_directory())
        except Exception:
            return '备份位置不可用，请点击“更改位置”重新设置'

    def hosts_load(self):
        try:
            content, self.hosts_original = core.read_hosts()
            self.hosts_dirty = False
            return {
                'ok': True,
                'content': content,
                'hosts_path': str(core.HOSTS),
                'backup_dir': self._backup_dir_text(),
                'status': '已读取系统 hosts；编辑后点击“保存修改”（支持 Ctrl+S）。',
            }
        except Exception as exc:
            self.hosts_original = None
            return {'ok': False, 'error': str(exc), 'backup_dir': self._backup_dir_text()}

    def hosts_set_dirty(self, dirty):
        self.hosts_dirty = bool(dirty)
        return {'ok': True}

    def hosts_default_text(self):
        return {'content': core.DEFAULT_HOSTS}

    def hosts_check_before_save(self, content):
        if self.hosts_busy:
            return {'ok': False, 'error': '正在等待管理员写入结果，请稍候。'}
        if self.hosts_original is None:
            return {'ok': False, 'error': '请先成功加载 hosts 文件'}
        try:
            core.validate_hosts(content)
            payload = content.replace('\r\n', '\n').replace('\n', '\r\n').encode('utf-8')
            if payload == self.hosts_original:
                self.hosts_dirty = False
                return {'ok': True, 'no_change': True, 'status': '内容与当前系统 hosts 一致，无需重复保存。'}
            return {'ok': True, 'no_change': False}
        except Exception as exc:
            return {'ok': False, 'error': str(exc)}

    def hosts_save_confirmed(self, content):
        if self.hosts_busy:
            return {'ok': False, 'error': '正在等待管理员写入结果'}
        try:
            if self.hosts_original is None:
                raise ValueError('请先成功加载 hosts 文件')
            core.validate_hosts(content)
            job = core.elevated_write(content, self.hosts_original)
            self.hosts_busy = True
            self.hosts_job = job
            self.hosts_job_started = time.monotonic()
            return {'ok': True, 'busy': True, 'status': '等待管理员授权和写入结果…'}
        except Exception as exc:
            return {'ok': False, 'error': str(exc)}

    def hosts_poll(self):
        if not self.hosts_busy or self.hosts_job is None:
            return {'busy': False}
        job = self.hosts_job
        result_path = job / 'result.json'
        try:
            result = json.loads(result_path.read_text(encoding='utf-8'))
        except (FileNotFoundError, json.JSONDecodeError):
            if time.monotonic() - self.hosts_job_started < 120:
                return {'busy': True}
            result = {'ok': False, 'error': '管理员助手未在 120 秒内返回结果。请重新加载 hosts 核实文件状态；如仍有授权窗口，请先取消。'}
        except OSError as exc:
            result = {'ok': False, 'error': f'无法读取管理员助手结果：{exc}。请重新加载核实 hosts 状态。'}

        self.hosts_busy = False
        self.hosts_job = None
        try:
            if result_path.exists() and result_path.read_text(encoding='utf-8'):
                for f in job.iterdir():
                    f.unlink(missing_ok=True)
                job.rmdir()
        except OSError:
            pass

        if result.get('ok'):
            reloaded = self.hosts_load()
            msg = result.get('warning') or f'已保存并刷新 DNS。原文件备份：{result.get("backup", "")}'
            return {
                'busy': False,
                'done': True,
                'ok': True,
                'status': msg,
                'content': reloaded.get('content'),
            }
        return {
            'busy': False,
            'done': True,
            'ok': False,
            'status': '写入失败，编辑内容已保留。',
            'error': result.get('error', '写入失败'),
        }

    def hosts_choose_backup_dir(self):
        if self.hosts_busy or self._window is None:
            return {'ok': False, 'cancelled': True}
        try:
            cur = core.get_backup_directory()
        except Exception:
            cur = core.DATA
        start_dir = str(cur if cur.is_dir() else Path.home())
        res = self._window.create_file_dialog(webview.FileDialog.FOLDER, directory=start_dir)
        if not res:
            return {'ok': False, 'cancelled': True}
        chosen = res[0] if isinstance(res, (list, tuple)) else res
        try:
            folder = core.set_backup_directory(chosen)
            return {
                'ok': True,
                'backup_dir': str(folder),
                'status': f'备份位置已保存：{folder}。仅影响今后的备份，旧备份保留在原位置。',
            }
        except Exception as exc:
            return {'ok': False, 'error': str(exc)}

    def hosts_pick_backup_file(self):
        if self.hosts_busy or self._window is None:
            return {'ok': False, 'cancelled': True}
        try:
            folder = core.get_backup_directory()
            folder.mkdir(parents=True, exist_ok=True)
        except Exception as exc:
            return {'ok': False, 'error': str(exc)}
        res = self._window.create_file_dialog(
            webview.FileDialog.OPEN,
            directory=str(folder),
            allow_multiple=False,
            file_types=('Hosts 备份 (*.hosts)', '所有文件 (*.*)'),
        )
        if not res:
            return {'ok': False, 'cancelled': True}
        chosen = res[0] if isinstance(res, (list, tuple)) else res
        try:
            raw = Path(chosen).read_bytes()
            try:
                content = raw.decode('utf-8-sig')
            except UnicodeDecodeError:
                content = raw.decode('mbcs' if sys.platform == 'win32' else 'latin-1')
            check = self.hosts_check_before_save(content)
            if not check.get('ok'):
                return check
            return {'ok': True, 'content': content, 'no_change': check.get('no_change', False), 'status': check.get('status', '')}
        except Exception as exc:
            return {'ok': False, 'error': str(exc)}

    # ---------------- 4. Network Speed ----------------
    def speed_start(self, profile):
        if self.speed_running:
            return {'ok': False}
        if profile not in network_speed.PROFILES:
            profile = next(iter(network_speed.PROFILES))
        self.speed_running = True
        self.speed_stop_event = threading.Event()
        self.speed_queue = queue.Queue()
        threading.Thread(
            target=network_speed.measure,
            args=(self.speed_stop_event, lambda kind, data: self.speed_queue.put((kind, data)), profile),
            daemon=True,
        ).start()
        return {'ok': True}

    def speed_stop(self):
        if self.speed_running and self.speed_stop_event is not None:
            self.speed_stop_event.set()
        return {'ok': True}

    def speed_poll(self):
        events = []
        terminal = False
        while True:
            try:
                kind, data = self.speed_queue.get_nowait()
            except queue.Empty:
                break
            if kind == 'stage':
                if self.speed_stop_event is None or not self.speed_stop_event.is_set():
                    events.append({'kind': 'stage', 'text': data})
            elif kind == 'progress':
                events.append({'kind': 'progress', 'value': float(data)})
            elif kind == 'metric':
                events.append({'kind': 'metric', 'key': data[0], 'value': f'{data[1]:.1f}'})
            elif kind == 'sample':
                events.append({'kind': 'sample', 'phase': data[0], 'speed': round(float(data[1]), 2), 'text': f'{data[1]:.1f}'})
            elif kind in ('done', 'cancelled', 'error'):
                terminal = True
                if kind == 'done':
                    msg = f'测试完成 · {dt.datetime.now():%H:%M:%S} · 已完成测试数据 {data / 1_000_000:.1f} MB'
                elif kind == 'cancelled':
                    msg = '测试已停止。未完成阶段的数值仅为过程采样。'
                else:
                    msg = str(data) + ' 未完成阶段的数值仅为过程采样。'
                events.append({'kind': kind, 'text': msg})
        if terminal:
            self.speed_running = False
        return {'running': self.speed_running, 'events': events}

    # ---------------- 5. Network Info ----------------
    def netinfo_refresh(self, online=True):
        if self.net_loading:
            return {'ok': False}
        self.net_loading = True
        self.net_online_enabled = bool(online)
        self.net_snapshot = {
            'ipv4': '正在查询…' if online else '未启用公网查询',
            'ipv6': '正在查询…' if online else '未启用公网查询',
            'ipv4_ok': False,
            'ipv6_ok': False,
            'geo4': '等待 IP 查询…' if online else '未启用公网查询',
            'geo4_raw': '',
            'geo4_ok': False,
            'geo6': '等待 IP 查询…' if online else '未启用公网查询',
            'geo6_raw': '',
            'geo6_ok': False,
            'local': None,
            'local_error': None,
            'status': '正在读取网卡信息…',
        }
        self.net_events = queue.Queue()
        self.net_pending = 3 if online else 1

        def worker(kind, fn):
            try:
                self.net_events.put((kind, True, fn()))
            except Exception as exc:
                self.net_events.put((kind, False, str(exc)))

        threading.Thread(target=worker, args=('local', network_info.local_info), daemon=True).start()
        if online:
            for ver in (4, 6):
                threading.Thread(target=worker, args=(ver, lambda v=ver: network_info.public_ip(v)), daemon=True).start()
        return {'ok': True}

    def _format_local_adapters(self, local):
        addresses, diagnostic = network_info.ipv6_summary(local)
        host_rows = [
            {'title': '主机名', 'value': local['hostname']},
            {'title': 'IPv6 分配状态', 'value': diagnostic},
        ]
        for addr in (addresses or ['未检测到']):
            host_rows.append({'title': '本机全局 IPv6', 'value': addr})
        adapters_out = []
        for adapter in local.get('adapters', []):
            rows = [
                ('网卡名称', adapter.get('name') or '未提供'),
                ('网卡型号', adapter.get('description') or '未提供'),
                ('接口索引', str(adapter.get('index') if adapter.get('index') is not None else '未知')),
            ]
            rows.extend(network_info.adapter_details(adapter))
            if adapter.get('dhcp_server'):
                rows.append(('DHCP 服务器', adapter['dhcp_server']))
            expanded = []
            for k, val in rows:
                if k == 'DHCP':
                    val = val.split(' · ')[0]
                parts = val.split(' / ') if k == '子网掩码 / 前缀' else val.split('\n')
                for idx, part in enumerate(parts, 1):
                    title = k if len(parts) == 1 else f'{k} ({idx})'
                    copyable = part not in ('未分配', '未配置', '未提供', '未检测到', '未知', '')
                    expanded.append({'title': title, 'value': part, 'copyable': copyable})
            adapters_out.append({'name': adapter.get('name') or '网卡', 'rows': expanded})
        return {'host_rows': host_rows, 'adapters': adapters_out}

    def _build_netinfo_copy_all(self):
        snap = self.net_snapshot
        lines = [
            'singletool · 网络信息',
            f'公网 IPv4：{snap.get("ipv4_val", "未查询")}',
            f'公网 IPv6：{snap.get("ipv6_val", "未查询")}',
        ]
        for ver in (4, 6):
            g = snap.get(f'geo{ver}_obj')
            if g:
                lines.append(f'IPv{ver} 归属地：{network_info.geo_text(g)}\n来源：{g["source"]}')
        local = snap.get('local_raw')
        if local:
            lines.append('主机名：' + local['hostname'])
            addresses, diagnostic = network_info.ipv6_summary(local)
            lines.append('IPv6 分配状态：' + diagnostic)
            lines.append('本机全局 IPv6（未验证外部可达）：' + (', '.join(addresses) or '未检测到'))
            for adapter in local['adapters']:
                lines.extend(['', adapter.get('name') or '网卡'])
                lines.append('网卡型号：' + (adapter.get('description') or '未提供'))
                lines.append('接口索引：' + str(adapter.get('index', '未知')))
                lines.extend(f'{k}：{v}' for k, v in network_info.adapter_details(adapter))
        elif snap.get('local_error'):
            lines.append('本地读取失败：' + snap['local_error'])
        return '\n'.join(lines)

    def netinfo_poll(self):
        snap = self.net_snapshot
        while True:
            try:
                kind, ok, value = self.net_events.get_nowait()
            except queue.Empty:
                break
            self.net_pending -= 1
            if kind == 'local':
                if ok:
                    snap['local_raw'] = value
                    snap['local'] = self._format_local_adapters(value)
                else:
                    snap['local_error'] = str(value)
            elif isinstance(kind, tuple) and kind[0] == 'geo':
                ver = kind[1]
                if ok:
                    text = network_info.geo_text(value)
                    snap[f'geo{ver}_obj'] = value
                    snap[f'geo{ver}'] = f'{text}\n来源：{value["source"]}'
                    snap[f'geo{ver}_raw'] = text
                    snap[f'geo{ver}_ok'] = True
                else:
                    snap[f'geo{ver}'] = str(value)
            elif kind in (4, 6):
                snap[f'ipv{kind}_val'] = value if ok else str(value)
                snap[f'ipv{kind}'] = value if ok else str(value)
                snap[f'ipv{kind}_ok'] = bool(ok)
                if ok:
                    self.net_pending += 1

                    def geo_worker(v=kind, ip=value):
                        try:
                            self.net_events.put((('geo', v), True, network_info.ip_location(ip)))
                        except Exception as exc:
                            self.net_events.put((('geo', v), False, str(exc)))

                    threading.Thread(target=geo_worker, daemon=True).start()
                else:
                    snap[f'geo{kind}'] = '公网 IP 未获取，未查询归属地。'
            if snap.get('local_raw') and snap.get('ipv6_ok') is False and self.net_online_enabled and 'ipv6_val' in snap:
                addresses, diagnostic = network_info.ipv6_summary(snap['local_raw'])
                snap['ipv6'] = '外部查询未成功。' + ('本机已分配全局 IPv6，请查看下方地址。' if addresses else diagnostic)

        if self.net_loading and self.net_pending <= 0:
            self.net_loading = False
            snap['status'] = f'更新于 {dt.datetime.now():%H:%M:%S}' + ('' if self.net_online_enabled else ' · 仅本地信息')

        return {
            'loading': self.net_loading,
            'ipv4': snap.get('ipv4', '等待查询'),
            'ipv4_ok': snap.get('ipv4_ok', False),
            'ipv6': snap.get('ipv6', '等待查询'),
            'ipv6_ok': snap.get('ipv6_ok', False),
            'geo4': snap.get('geo4', '等待查询'),
            'geo4_raw': snap.get('geo4_raw', ''),
            'geo4_ok': snap.get('geo4_ok', False),
            'geo6': snap.get('geo6', '等待查询'),
            'geo6_raw': snap.get('geo6_raw', ''),
            'geo6_ok': snap.get('geo6_ok', False),
            'local': snap.get('local'),
            'local_error': snap.get('local_error'),
            'status': snap.get('status', ''),
            'copy_all': self._build_netinfo_copy_all() if not self.net_loading and snap else '',
        }

    # ---------------- 6. Network Diagnostic ----------------
    def diag_start(self, kind, host, port):
        if self.diag_running:
            return {'ok': False, 'error': '诊断正在进行中，请稍候…'}
        try:
            cleaned_host = ops.clean_host(host)
            port_str = str(port or '').strip()
            if kind == '端口检测':
                try:
                    num = int(port_str)
                except ValueError:
                    raise ValueError('端口必须是 1–65535 的整数') from None
                if not 1 <= num <= 65535:
                    raise ValueError('端口范围为 1–65535')
        except ValueError as exc:
            return {'ok': False, 'error': str(exc)}

        self.diag_running = True
        self.diag_result = None

        def worker():
            try:
                out = ops.diagnose(kind, cleaned_host, port_str)
                self.diag_result = {'ok': True, 'output': out, 'status': '测试完成。失败可能由目标或网络策略引起，可换一种检测方式交叉验证。'}
            except Exception as exc:
                self.diag_result = {'ok': False, 'output': '', 'status': '操作失败：' + str(exc)}
            finally:
                self.diag_running = False

        threading.Thread(target=worker, daemon=True).start()
        return {'ok': True}

    def diag_poll(self):
        if self.diag_running:
            return {'running': True}
        res = self.diag_result
        self.diag_result = None
        return {'running': False, 'result': res}

    # ---------------- 7. Image Toolbox ----------------
    def _image_selection_summary(self):
        if not self.image_inputs:
            return '尚未选择图片'
        first = Path(self.image_inputs[0]).name
        return f'已选 {len(self.image_inputs)} 张图片 · 首张：{first}'

    def image_pick_files(self):
        if self.image_running or self._window is None:
            return {'ok': False}
        res = self._window.create_file_dialog(
            webview.FileDialog.OPEN,
            allow_multiple=True,
            file_types=('图片 (*.jpg;*.jpeg;*.png;*.webp;*.bmp;*.tif;*.tiff;*.ico)', '所有文件 (*.*)'),
        )
        if not res:
            return {'ok': False, 'cancelled': True}
        self.image_inputs = list(res) if isinstance(res, (list, tuple)) else [res]
        return {'ok': True, 'count': len(self.image_inputs), 'summary': self._image_selection_summary()}

    def image_clear_files(self):
        if self.image_running:
            return {'ok': False}
        self.image_inputs = []
        return {'ok': True, 'count': 0, 'summary': '尚未选择图片'}

    def image_pick_output_dir(self):
        if self.image_running or self._window is None:
            return {'ok': False}
        start = str(self.image_output_dir if self.image_output_dir.is_dir() else Path.home())
        res = self._window.create_file_dialog(webview.FileDialog.FOLDER, directory=start)
        if not res:
            return {'ok': False, 'cancelled': True}
        chosen = res[0] if isinstance(res, (list, tuple)) else res
        self.image_output_dir = Path(chosen)
        return {'ok': True, 'output_dir': str(self.image_output_dir)}

    def image_open_output_dir(self):
        try:
            self.image_output_dir.mkdir(parents=True, exist_ok=True)
            if sys.platform == 'win32':
                os.startfile(str(self.image_output_dir))
            else:
                subprocess.Popen(['xdg-open', str(self.image_output_dir)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            return {'ok': True}
        except OSError as exc:
            return {'ok': False, 'error': str(exc)}

    def image_start(self, fmt, max_w, max_h, quality):
        if self.image_running:
            return {'ok': False, 'error': '正在处理中，请稍候…'}
        if not self.image_inputs:
            return {'ok': False, 'error': '请先选择至少一张图片'}
        try:
            w = int(str(max_w or '0').strip() or '0')
            h = int(str(max_h or '0').strip() or '0')
            q = int(str(quality or '85').strip() or '85')
        except ValueError:
            return {'ok': False, 'error': '宽高和质量必须是整数'}
        if not 0 <= w <= 20000 or not 0 <= h <= 20000 or not 1 <= q <= 95:
            return {'ok': False, 'error': '宽高范围 0–20000，质量范围 1–95'}

        files = list(self.image_inputs)
        folder = self.image_output_dir
        self.image_running = True
        self.image_result = None

        def worker():
            lines = []
            success = 0
            for src in files:
                try:
                    out_path, size, before, after = ops.convert_image(src, folder, fmt, w, h, q)
                    lines.append(
                        f'✓ {Path(src).name} → {out_path.name}\n'
                        f'   {size[0]}×{size[1]} · {before / 1024:.1f} KB → {after / 1024:.1f} KB\n'
                        f'   {out_path}'
                    )
                    success += 1
                except Exception as exc:
                    lines.append(f'✗ {Path(src).name}：{exc}')
            self.image_result = {
                'ok': True,
                'output': '\n\n'.join(lines),
                'status': f'处理完成：{success}/{len(files)} 张成功。输出文件大小可能因格式而增加。',
            }
            self.image_running = False

        threading.Thread(target=worker, daemon=True).start()
        return {'ok': True}

    def image_poll(self):
        if self.image_running:
            return {'running': True}
        res = self.image_result
        self.image_result = None
        return {'running': False, 'result': res}

    # ---------------- 8. QR Tool ----------------
    def qr_generate(self, text):
        try:
            img = ops.make_qr(text or '')
            self.qr_image = img
            buf = io.BytesIO()
            img.save(buf, format='PNG')
            b64 = base64.b64encode(buf.getvalue()).decode('ascii')
            return {
                'ok': True,
                'data_url': f'data:image/png;base64,{b64}',
                'status': '已生成二维码。保存 PNG 可保留原始清晰度，预览仅用于查看。',
            }
        except Exception as exc:
            return {'ok': False, 'error': str(exc)}

    def qr_save_png(self):
        if self.qr_image is None:
            return {'ok': False, 'error': '请先生成二维码'}
        if self._window is None:
            return {'ok': False}
        res = self._window.create_file_dialog(
            webview.FileDialog.SAVE,
            save_filename='二维码.png',
            file_types=('PNG 图片 (*.png)',),
        )
        if not res:
            return {'ok': False, 'cancelled': True}
        target = Path(res[0] if isinstance(res, (list, tuple)) else res)
        if target.suffix.lower() != '.png':
            target = target.with_suffix('.png')
        try:
            self.qr_image.save(target, format='PNG')
            return {'ok': True, 'status': f'二维码已保存：{target}'}
        except Exception as exc:
            return {'ok': False, 'error': str(exc)}

    def qr_decode_file(self):
        if self._window is None:
            return {'ok': False}
        res = self._window.create_file_dialog(
            webview.FileDialog.OPEN,
            allow_multiple=False,
            file_types=('图片 (*.png;*.jpg;*.jpeg;*.webp;*.bmp)', '所有文件 (*.*)'),
        )
        if not res:
            return {'ok': False, 'cancelled': True}
        chosen = res[0] if isinstance(res, (list, tuple)) else res
        try:
            decoded = ops.read_qr(chosen)
            return {'ok': True, 'text': decoded, 'status': '已识别，可复制内容。不会自动打开识别出的链接。'}
        except Exception as exc:
            return {'ok': False, 'error': str(exc)}

    def qr_clear(self):
        self.qr_image = None
        return {'ok': True}

    # ---------------- 9. Time Tools & Pomodoro ----------------
    def clock_sync_now(self):
        started = self.network_clock.start_sync()
        return {'ok': True, 'started': started, 'message': self.network_clock.message, 'pending': self.network_clock.pending}

    def clock_snapshot(self, analog_city='本地时间', world_cities=None):
        clk = self.network_clock
        if clk.pending:
            clk.poll()
        if not clk.pending and clk.monotonic() >= clk.next_sync:
            clk.start_sync()
        now = clk.now()
        local_now = now.astimezone()
        local_date = local_now.date()

        target = local_now if (not analog_city or analog_city == '本地时间') else city_time(analog_city, now)
        off = target.strftime('%z')
        weekdays = '一二三四五六日'
        analog_ms = target.microsecond // 1000
        analog_info = {
            'digital': f'{target:%H:%M:%S}.{analog_ms:03d}',
            'date': f'{target:%Y-%m-%d}  周{weekdays[target.weekday()]}  ·  UTC{off[:3]}:{off[3:]}',
            'hour': target.hour,
            'minute': target.minute,
            'second': target.second,
            'microsecond': target.microsecond,
            'base_ms': ((target.hour * 60 + target.minute) * 60 + target.second) * 1000 + analog_ms,
        }

        cards = []
        for city in (world_cities or []):
            if city not in CITIES:
                continue
            val = city_time(city, now)
            coff = val.strftime('%z')
            day_diff = (val.date() - local_date).days
            rel = '与本地同日' if day_diff == 0 else ('比本地晚一天' if day_diff > 0 else '比本地早一天')
            val_ms = val.microsecond // 1000
            cards.append({
                'city': city,
                'time': f'{val:%H:%M:%S}.{val_ms:03d}',
                'base_ms': ((val.hour * 60 + val.minute) * 60 + val.second) * 1000 + val_ms,
                'date': f'{val:%Y-%m-%d}  周{weekdays[val.weekday()]}',
                'zone': f'UTC{coff[:3]}:{coff[3:]} · {rel}' + (' · 夏令时' if val.dst() else ''),
            })

        return {
            'sync_message': clk.message,
            'sync_pending': clk.pending,
            'analog': analog_info,
            'world': cards,
        }

    def stopwatch_action(self, action):
        if action == 'toggle':
            if self.stopwatch.running:
                self.stopwatch.pause()
            else:
                self.stopwatch.start()
        elif action == 'lap':
            self.stopwatch.lap()
        elif action == 'reset':
            self.stopwatch.reset()
        return self.stopwatch_state()

    def stopwatch_state(self):
        laps = [
            {
                'index': f'#{i:02}',
                'split': duration_text(split, True),
                'total': duration_text(total, True),
            }
            for i, (split, total) in enumerate(self.stopwatch.laps, 1)
        ]
        copy_text = '\n'.join(f'{item["index"]}  单段 {item["split"]}  累计 {item["total"]}' for item in laps)
        return {
            'running': self.stopwatch.running,
            'elapsed_num': self.stopwatch.elapsed,
            'display': duration_text(self.stopwatch.elapsed, True),
            'laps': laps,
            'copy_text': copy_text,
        }

    def countdown_action(self, action, h_str='0', m_str='5', s_str='0'):
        if action == 'reset':
            self.countdown.reset()
            return {'ok': True, **self.countdown_state()}
        if action == 'toggle':
            if self.countdown.running:
                if self.countdown.poll():
                    self.beep()
                    return {'ok': True, 'expired': True, **self.countdown_state()}
                self.countdown.pause()
                return {'ok': True, 'status': '已暂停。点击继续，或重置后修改时长。', **self.countdown_state()}
            try:
                if self.countdown.remaining > 0:
                    self.countdown.start()
                else:
                    raw = [str(h_str or '').strip(), str(m_str or '').strip(), str(s_str or '').strip()]
                    if not any(raw):
                        raise ValueError('请填写倒计时时长')
                    try:
                        h, m, s = (int(x) if x else 0 for x in raw)
                    except ValueError:
                        raise ValueError('小时、分钟和秒必须是有效整数') from None
                    if h < 0 or not 0 <= m <= 59 or not 0 <= s <= 59:
                        raise ValueError('小时须不小于 0，分钟和秒须在 0–59 之间')
                    total = h * 3600 + m * 60 + s
                    if not 1 <= total <= 359999:
                        raise ValueError('时长须大于 0 且不超过 99 小时 59 分 59 秒')
                    self.countdown.start(total)
                return {'ok': True, 'status': '倒计时进行中…', **self.countdown_state()}
            except ValueError as exc:
                return {'ok': False, 'error': str(exc), **self.countdown_state()}
        return {'ok': True, **self.countdown_state()}

    def countdown_state(self):
        expired = self.countdown.poll()
        if expired:
            self.beep()
        rem = self.countdown.remaining
        return {
            'running': self.countdown.running,
            'remaining': rem,
            'display': duration_text(rem, True),
            'expired': expired,
            'editable': (not self.countdown.running and rem <= 0),
        }

    def _pomo_snapshot(self, ended=None, status=None):
        dur = max(1, self.pomo.durations[self.pomo.stage])
        progress = round(max(0.0, min(1.0, 1.0 - self.pomo.remaining / dur)), 4)
        editable = not (self.pomo.phase_started or self.pomo.completed or self.pomo.stage != '专注')
        notice = None
        if ended:
            self.beep()
            notice = f'{ended}结束，下一阶段：{self.pomo.stage}。' + ('已自动开始。' if self.pomo.running else '点击开始继续。')
            status = notice
        return {
            'ok': True,
            'stage': self.pomo.stage,
            'running': self.pomo.running,
            'phase_started': self.pomo.phase_started,
            'remaining': self.pomo.remaining,
            'display': duration_text(self.pomo.remaining, True),
            'completed': self.pomo.completed,
            'focused_minutes': int(self.pomo.focused_seconds) // 60,
            'progress': progress,
            'editable': editable,
            'has_progress': bool(self.pomo.phase_started or self.pomo.completed or self.pomo.focus_credit),
            'notice': notice,
            'status': status,
        }

    def pomo_poll(self, auto_next=False):
        ended = self.pomo.poll(bool(auto_next))
        return self._pomo_snapshot(ended=ended)

    def pomo_action(self, action, focus='25', short='5', long_break='15', rounds='4', auto_next=False):
        auto = bool(auto_next)
        if action == 'toggle':
            try:
                ended = self.pomo.poll(auto)
                if ended:
                    return self._pomo_snapshot(ended=ended)
                if self.pomo.running:
                    ended = self.pomo.pause(auto)
                    if ended:
                        return self._pomo_snapshot(ended=ended)
                    return self._pomo_snapshot(status='已暂停，可继续或重置后修改设置。')
                if self.pomo.stage == '专注' and not self.pomo.phase_started and not self.pomo.completed:
                    try:
                        f_m, s_m, l_m, r_n = (int(str(v).strip()) for v in (focus, short, long_break, rounds))
                    except ValueError:
                        raise ValueError('请输入有效的整数分钟和轮数') from None
                    if any(not 1 <= n <= 180 for n in (f_m, s_m, l_m)) or not 1 <= r_n <= 12:
                        raise ValueError('专注与休息为 1–180 分钟，长休息间隔为 1–12 轮')
                    self.pomo.configure(f_m * 60, s_m * 60, l_m * 60, r_n)
                self.pomo.start()
                return self._pomo_snapshot(status=f'{self.pomo.stage}进行中…')
            except ValueError as exc:
                snap = self._pomo_snapshot()
                snap['ok'] = False
                snap['error'] = '请检查设置：' + str(exc)
                return snap
        elif action == 'skip':
            ended = self.pomo.poll(auto)
            if ended:
                return self._pomo_snapshot(ended=ended)
            self.pomo.skip(auto)
            return self._pomo_snapshot(status=f'已跳过，下一阶段：{self.pomo.stage}')
        elif action == 'reset':
            self.pomo.reset()
            try:
                f_m, s_m, l_m, r_n = (int(str(v).strip()) for v in (focus, short, long_break, rounds))
                if all(1 <= n <= 180 for n in (f_m, s_m, l_m)) and 1 <= r_n <= 12:
                    self.pomo.configure(f_m * 60, s_m * 60, l_m * 60, r_n)
            except ValueError:
                pass
            return self._pomo_snapshot(status='已重置。可修改设置后重新开始。')
        return self._pomo_snapshot()

    # ---------------- 10. Random Lottery ----------------
    def _lottery_model(self, mode):
        if mode == '数字抽奖':
            return self.number_lottery
        if mode == '轮盘抽奖':
            return self.wheel_lottery
        return self.lottery

    def _format_num(self, val, end_val, pad_zero):
        return format_draw_number(val, end_val, bool(pad_zero))

    def lottery_import_names(self):
        if self.lottery_roll.busy or self._window is None:
            return {'ok': False}
        res = self._window.create_file_dialog(
            webview.FileDialog.OPEN,
            allow_multiple=False,
            file_types=('名单文件 (*.txt;*.csv)', '文本文件 (*.txt)', 'CSV 表格 (*.csv)', '所有文件 (*.*)'),
        )
        if not res:
            return {'ok': False, 'cancelled': True}
        chosen = Path(res[0] if isinstance(res, (list, tuple)) else res)
        try:
            raw = chosen.read_bytes()
            text = None
            for enc in ('utf-8-sig', 'utf-8', 'gb18030'):
                try:
                    text = raw.decode(enc)
                    break
                except UnicodeDecodeError:
                    continue
            if text is None:
                raise ValueError('无法识别文件编码，请使用 UTF-8 或 GBK/GB18030 编码。')
            names = parse_import_names(text, chosen.suffix.lower() == '.csv')
            if not names:
                raise ValueError('文件中未读取到有效名单。')
            return {'ok': True, 'names': names, 'status': f'已导入 {len(names)} 位成员。'}
        except Exception as exc:
            return {'ok': False, 'error': str(exc)}

    def lottery_parse_wheel_batch(self, text):
        items = parse_wheel_text(text or '')
        if not items:
            return {'ok': False, 'error': '请至少输入一个有效选项。'}
        return {'ok': True, 'items': [{'name': n, 'weight': w} for n, w in items]}

    def lottery_save_presets(self, presets):
        if self.lottery_roll.busy:
            return {'ok': False, 'error': '抽奖进行中无法修改奖项'}
        if not isinstance(presets, list):
            return {'ok': False, 'error': '奖项数据格式无效。'}
        cleaned = []
        for item in presets:
            if not isinstance(item, dict):
                return {'ok': False, 'error': '奖项数据格式无效。'}
            name = str(item.get('name', '')).strip()
            if not name:
                return {'ok': False, 'error': '奖项名称不能为空。'}
            try:
                cnt = int(str(item.get('count', '1')).strip())
                if not 1 <= cnt <= 10000:
                    raise ValueError
            except (ValueError, TypeError):
                return {'ok': False, 'error': f'“{name}”的计划人数须为 1–10000 的整数。'}
            try:
                drawn = max(0, int(item.get('drawn', 0)))
            except (ValueError, TypeError):
                drawn = 0
            cleaned.append({'name': name, 'count': cnt, 'drawn': drawn})
        if not cleaned:
            return {'ok': False, 'error': '请至少保留 1 个奖项。'}
        self.lottery_presets = cleaned
        return {'ok': True, 'presets': self.lottery_presets}

    def lottery_inspect(self, payload):
        mode = payload.get('mode', '名单抽奖')
        count_raw = str(payload.get('count', '1')).strip()
        try:
            count = int(count_raw)
            valid_count = 1 <= count <= 10000
        except ValueError:
            count = 0
            valid_count = False

        if mode == '轮盘抽奖':
            equal = bool(payload.get('wheel_equal', False))
            exclude = bool(payload.get('wheel_exclude', False))
            rows = payload.get('wheel_rows', [])
            raw_pairs = [(str(r.get('name', '')), '1' if equal else str(r.get('weight', '0'))) for r in rows]
            weights = []
            valid = True
            for r in rows:
                nm = str(r.get('name', '')).strip()
                if exclude and nm in self.wheel_lottery.drawn:
                    weights.append(0.0)
                    continue
                try:
                    w = 1.0 if equal else float(str(r.get('weight', '0')))
                    if not (w > 0) or w == float('inf'):
                        raise ValueError
                    weights.append(w)
                except ValueError:
                    weights.append(0.0)
                    valid = False
            total = sum(weights)
            pcts = []
            for r, w in zip(rows, weights):
                nm = str(r.get('name', '')).strip()
                if exclude and nm in self.wheel_lottery.drawn:
                    pcts.append('已中')
                else:
                    pcts.append(f'{w / total * 100:.1f}%' if total > 0 and w > 0 else '—')
            try:
                eligible = self.wheel_lottery.eligible(raw_pairs, exclude)
                if not eligible:
                    summary = '当前轮盘选项已全部抽完，请重置或关闭排除'
                elif equal:
                    summary = f'可抽 {len(eligible)}/{len(raw_pairs)} 项 · 均等分配 · 每轮抽取 1 项'
                else:
                    summary = f'可抽 {len(eligible)}/{len(raw_pairs)} 项 · 总比例 {sum(w for _, w in eligible):g} · 每轮抽取 1 项'
                detail = f'共 {len(eligible)} 个可抽选项 · 点击轮盘或按空格开始抽奖' if eligible else summary
                slices = [{'name': n, 'weight': w} for n, w in eligible]
            except ValueError as exc:
                summary = str(exc) if (not valid or any(not str(r.get('name', '')).strip() for r in rows)) else '请检查轮盘选项'
                detail = summary
                slices = []
            return {
                'summary': summary,
                'pcts': pcts,
                'slices': slices,
                'detail': detail,
                'rounds': self.wheel_lottery.rounds,
                'winners': list(self.wheel_lottery.winners),
                'history': list(self.wheel_lottery.history),
                'all_history': self.lottery_all_history,
            }

        if mode == '数字抽奖':
            exclude = bool(payload.get('exclude', True))
            pad_zero = bool(payload.get('pad_zero', False))
            try:
                start = int(str(payload.get('start', '1')).strip())
                end = int(str(payload.get('end', '100')).strip())
                avail = self.number_lottery.available(start, end, exclude)
                summary = f'{start}–{end} 号 · 共 {end - start + 1} 个 · 可抽取 {avail} 个'
                if not valid_count:
                    prompt = {'headline': '请设置抽取数量', 'subline': '每轮抽取数量须为 1–10000 的整数', 'ready': False}
                    detail = '等待设置抽取数量'
                elif avail <= 0:
                    prompt = {'headline': '号码已全部抽完', 'subline': '请点击重置抽奖或关闭“排除之前已中奖项”', 'ready': False}
                    detail = '当前可抽取 0 个号码'
                elif count > avail:
                    prompt = {'headline': f'准备抽取 {count} 个号码', 'subline': f'当前仅剩 {avail} 个可抽号码（范围 {start}–{end}）', 'ready': False}
                    detail = '可抽号码不足，请调整抽取数量'
                else:
                    prompt = {'headline': f'准备抽取 {count} 个号码', 'subline': f'范围 {start}–{end} 号 · 可抽取 {avail} 个 · 点击舞台或按空格开始', 'ready': True}
                    detail = f'范围 {start}–{end} 号 · 按空格开始抽奖'
                end_for_fmt = end
            except ValueError as exc:
                msg = '起始号和结束号必须是整数。' if 'invalid literal' in str(exc) else str(exc)
                summary = msg
                prompt = {'headline': '请检查号码范围', 'subline': msg, 'ready': False}
                detail = msg
                end_for_fmt = self.lottery_roll_end
            formatted_winners = [self._format_num(v, end_for_fmt, pad_zero) for v in self.number_lottery.winners]
            return {
                'summary': summary,
                'prompt': prompt,
                'detail': detail,
                'rounds': self.number_lottery.rounds,
                'winners': formatted_winners,
                'all_history': self.lottery_all_history,
            }

        # Name lottery
        exclude = bool(payload.get('exclude', True))
        text = str(payload.get('names_text', ''))
        names, duplicates = parse_names(text)
        avail = len(self.lottery.eligible(names, exclude))
        summary = f'名单 {len(names)} 人 · 可抽取 {avail} 人' + (f' · 已合并 {duplicates} 个重复项' if duplicates else '')
        if not names:
            prompt = {'headline': '请先输入或导入名单', 'subline': '在上方输入成员名单（每行一位）或点击“导入名单”', 'ready': False}
            detail = '名单 0 人 · 等待导入名单'
        elif not valid_count:
            prompt = {'headline': '请设置抽取数量', 'subline': '每轮抽取数量须为 1–10000 的整数', 'ready': False}
            detail = '等待设置抽取数量'
        elif avail <= 0:
            prompt = {'headline': '名单已全部抽完', 'subline': '请点击重置抽奖或关闭“排除之前已中奖项”', 'ready': False}
            detail = '当前可抽取 0 人'
        elif count > avail:
            prompt = {'headline': f'准备抽取 {count} 人', 'subline': f'当前仅剩 {avail} 人可抽（名单共 {len(names)} 人）', 'ready': False}
            detail = '可抽人数不足，请调整抽取数量'
        else:
            prompt = {'headline': f'准备抽取 {count} 人', 'subline': f'名单 {len(names)} 人 · 可抽取 {avail} 人 · 点击舞台或按空格开始', 'ready': True}
            detail = f'可抽取 {avail} 人 · 按空格开始抽奖'
        return {
            'summary': summary,
            'prompt': prompt,
            'detail': detail,
            'rounds': self.lottery.rounds,
            'winners': list(self.lottery.winners),
            'all_history': self.lottery_all_history,
        }

    def lottery_start(self, payload):
        if self.lottery_roll.busy:
            return {'ok': False, 'error': '抽奖正在进行中'}
        mode = payload.get('mode', '名单抽奖')
        self.lottery_active_mode = mode
        model = self._lottery_model(mode)
        self.lottery_current_event = str(payload.get('event', '')).strip() or '幸运抽奖'
        self.lottery_current_prize = str(payload.get('prize', '')).strip() or '幸运奖'
        self.lottery_pad_zero = bool(payload.get('pad_zero', False))

        try:
            if mode == '轮盘抽奖':
                equal = bool(payload.get('wheel_equal', False))
                exclude = bool(payload.get('wheel_exclude', False))
                rows = payload.get('wheel_rows', [])
                raw_pairs = [(str(r.get('name', '')), '1' if equal else str(r.get('weight', '0'))) for r in rows]
                items = model.eligible(raw_pairs, exclude)
                if not items:
                    raise ValueError('当前轮盘选项已全部抽完，请重置或关闭排除。')
                self.lottery_wheel_items = items
                self.lottery_wheel_target_idx = None
                self.lottery_wheel_target_name = None
                self.lottery_roll.start(model, lambda n: [self.lottery_wheel_target_name or items[0][0]], 1)
                return {
                    'ok': True,
                    'mode': mode,
                    'slices': [{'name': n, 'weight': w} for n, w in items],
                }

            try:
                count = int(str(payload.get('count', '1')).strip())
            except ValueError:
                raise ValueError('抽取数量必须是正整数。') from None
            if not 1 <= count <= 10000:
                raise ValueError('每轮抽取数量须为 1–10000。')
            exclude = bool(payload.get('exclude', True))
            if mode == '数字抽奖':
                try:
                    start = int(str(payload.get('start', '1')).strip())
                    end = int(str(payload.get('end', '100')).strip())
                except ValueError:
                    raise ValueError('起始号和结束号必须是整数。') from None
                self.lottery_roll_end = end
                picker = lambda n, s=start, e=end, ex=exclude: model.pick(s, e, n, ex)
            else:
                text = str(payload.get('names_text', ''))
                picker = lambda n, tx=text, ex=exclude: model.pick(tx, n, ex)
            self.lottery_roll.start(model, picker, count)
            preview = list(self.lottery_roll.values)
            formatted = (
                [self._format_num(v, self.lottery_roll_end, self.lottery_pad_zero) for v in preview]
                if mode == '数字抽奖'
                else [str(v) for v in preview]
            )
            return {'ok': True, 'mode': mode, 'preview': formatted}
        except ValueError as exc:
            return {'ok': False, 'error': str(exc)}

    def lottery_spin(self):
        if not self.lottery_roll.busy:
            return {'ok': False}
        mode = self.lottery_active_mode
        if mode == '轮盘抽奖':
            return {'ok': True, 'preview': []}
        try:
            vals = self.lottery_roll.spin()
            formatted = (
                [self._format_num(v, self.lottery_roll_end, self.lottery_pad_zero) for v in vals]
                if mode == '数字抽奖'
                else [str(v) for v in vals]
            )
            return {'ok': True, 'preview': formatted}
        except ValueError as exc:
            self.lottery_roll.cancel()
            return {'ok': False, 'error': str(exc)}

    def lottery_stop(self):
        if not self.lottery_roll.stop():
            return {'ok': False}
        if self.lottery_active_mode == '轮盘抽奖':
            idx, name = self.wheel_lottery.pick(self.lottery_wheel_items, False)
            self.lottery_wheel_target_idx = idx
            self.lottery_wheel_target_name = name
            total = sum(w for _, w in self.lottery_wheel_items)
            cum = sum(w for _, w in self.lottery_wheel_items[:idx]) * 360.0 / total
            extent = self.lottery_wheel_items[idx][1] * 360.0 / total
            offset = self.wheel_lottery.random.uniform(0.2, 0.8) if len(self.lottery_wheel_items) > 1 else 0.5
            return {
                'ok': True,
                'target_index': idx,
                'target_name': name,
                'target_angle_rel': cum + offset * extent,
            }
        return {'ok': True}

    def lottery_reveal(self, active_preset_index=None, sound=False):
        try:
            if not self.lottery_roll.reveal():
                return {'ok': False}
        except ValueError as exc:
            self.lottery_roll.cancel()
            return {'ok': False, 'error': str(exc)}

        mode = self.lottery_active_mode
        model = self._lottery_model(mode)
        if mode == '数字抽奖':
            formatted = [self._format_num(v, self.lottery_roll_end, self.lottery_pad_zero) for v in model.winners]
        else:
            formatted = [str(v) for v in model.winners]

        self.lottery_all_history.append({
            'round': model.rounds,
            'time': dt.datetime.now().strftime('%H:%M:%S'),
            'mode': mode,
            'event': self.lottery_current_event,
            'prize': self.lottery_current_prize,
            'winners': formatted,
        })

        # Update preset drawn count
        target_idx = None
        if isinstance(active_preset_index, int) and 0 <= active_preset_index < len(self.lottery_presets):
            if self.lottery_presets[active_preset_index]['name'] == self.lottery_current_prize:
                target_idx = active_preset_index
        if target_idx is None:
            for i, p in enumerate(self.lottery_presets):
                if p['name'] == self.lottery_current_prize:
                    target_idx = i
                    break
        next_remaining = None
        if target_idx is not None:
            self.lottery_presets[target_idx]['drawn'] += len(model.winners)
            rem = self.lottery_presets[target_idx]['count'] - self.lottery_presets[target_idx]['drawn']
            if rem > 0 and target_idx == active_preset_index:
                next_remaining = rem

        if sound:
            self.beep()

        return {
            'ok': True,
            'rounds': model.rounds,
            'winners': formatted,
            'wheel_history': list(self.wheel_lottery.history) if mode == '轮盘抽奖' else [],
            'wheel_highlight': self.lottery_wheel_target_idx if mode == '轮盘抽奖' else None,
            'all_history': self.lottery_all_history,
            'presets': self.lottery_presets,
            'next_remaining': next_remaining,
        }

    def lottery_cancel(self):
        cancelled = self.lottery_roll.cancel()
        self.lottery_wheel_target_idx = None
        self.lottery_wheel_target_name = None
        return {'ok': True, 'cancelled': cancelled}

    def lottery_reset(self, mode):
        if self.lottery_roll.busy:
            return {'ok': False}
        model = self._lottery_model(mode)
        model.reset()
        for item in self.lottery_presets:
            item['drawn'] = 0
        return {'ok': True, 'presets': self.lottery_presets}

    def lottery_export_history(self):
        if self.lottery_roll.busy or not self.lottery_all_history or self._window is None:
            return {'ok': False}
        res = self._window.create_file_dialog(
            webview.FileDialog.SAVE,
            save_filename='抽奖记录.csv',
            file_types=('CSV 表格 (*.csv)', '文本文件 (*.txt)'),
        )
        if not res:
            return {'ok': False, 'cancelled': True}
        target = Path(res[0] if isinstance(res, (list, tuple)) else res)
        if not target.suffix:
            target = target.with_suffix('.csv')
        try:
            if target.suffix.lower() == '.csv':
                with target.open('w', encoding='utf-8-sig', newline='') as f:
                    writer = csv.writer(f)
                    writer.writerow(['轮次', '时间', '模式', '活动名称', '奖项', '中奖结果'])
                    for r in self.lottery_all_history:
                        writer.writerow([r['round'], r['time'], r['mode'], r['event'], r['prize'], '、'.join(r['winners'])])
            else:
                lines = [
                    f'[{r["time"]}] 第 {r["round"]} 轮 | {r["mode"]} | {r["event"]} - {r["prize"]} | ' + '、'.join(r['winners'])
                    for r in self.lottery_all_history
                ]
                target.write_text('\n'.join(lines), encoding='utf-8')
            return {'ok': True, 'status': f'已导出 {len(self.lottery_all_history)} 轮记录：{target.name}'}
        except OSError as exc:
            return {'ok': False, 'error': str(exc)}

    # -------------------- 11. PC Performance & Load Monitor --------------------
    def _ensure_sys_monitor(self):
        with self._sys_monitor_lock:
            if self._sys_monitor is None:
                self._sys_monitor = SystemMonitor()
            return self._sys_monitor

    def perf_snapshot(self, sort_by='memory'):
        mon = self._ensure_sys_monitor()
        return mon.snapshot(sort_by='cpu' if sort_by == 'cpu' else 'memory')
