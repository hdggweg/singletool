"""Timing state uses monotonic clocks so changing the wall clock is harmless."""
import time
import math
from datetime import datetime, timezone
from zoneinfo import ZoneInfo

CITIES = {
    '北京': 'Asia/Shanghai', '香港': 'Asia/Hong_Kong', '东京': 'Asia/Tokyo',
    '首尔': 'Asia/Seoul', '新加坡': 'Asia/Singapore', '曼谷': 'Asia/Bangkok',
    '新德里': 'Asia/Kolkata', '迪拜': 'Asia/Dubai', '悉尼': 'Australia/Sydney',
    '奥克兰': 'Pacific/Auckland', '伦敦': 'Europe/London', '巴黎': 'Europe/Paris',
    '柏林': 'Europe/Berlin', '莫斯科': 'Europe/Moscow', '纽约': 'America/New_York',
    '芝加哥': 'America/Chicago', '洛杉矶': 'America/Los_Angeles',
    '温哥华': 'America/Vancouver', '圣保罗': 'America/Sao_Paulo', 'UTC': 'UTC',
}

def city_time(city, now=None):
    return (now or datetime.now(timezone.utc)).astimezone(ZoneInfo(CITIES[city]))

def duration_text(seconds, milliseconds=False):
    value = max(0, int(seconds * 1000) if milliseconds else math.ceil(seconds))
    whole = value // 1000 if milliseconds else value
    text = f'{whole//3600:02}:{whole//60%60:02}:{whole%60:02}'
    return text + f'.{value%1000:03}' if milliseconds else text

class Stopwatch:
    def __init__(self, clock=time.monotonic):
        self.clock = clock
        self.reset()

    def reset(self):
        self.accumulated = 0.0
        self.started = None
        self.laps = []

    @property
    def running(self): return self.started is not None

    @property
    def elapsed(self):
        return self.accumulated + (self.clock() - self.started if self.running else 0)

    def start(self):
        if not self.running: self.started = self.clock()

    def pause(self):
        if self.running:
            self.accumulated = self.elapsed
            self.started = None

    def lap(self):
        if not self.running: return None
        elapsed = self.elapsed
        previous = self.laps[-1][1] if self.laps else 0
        result = (elapsed - previous, elapsed)
        self.laps.append(result)
        return result

class Countdown:
    def __init__(self, clock=time.monotonic):
        self.clock = clock
        self.reset()

    def reset(self):
        self.deadline = None
        self.saved = 0.0
        self.finished = False

    @property
    def running(self): return self.deadline is not None

    @property
    def remaining(self):
        return max(0, self.deadline - self.clock()) if self.running else self.saved

    def start(self, seconds=None):
        if self.running: return
        if seconds is not None:
            if not 0 < seconds <= 359999: raise ValueError('请输入 1 秒到 99 小时 59 分 59 秒的时长')
            self.saved = seconds
        if self.saved <= 0: raise ValueError('请先设置倒计时时长')
        self.finished = False
        self.deadline = self.clock() + self.saved

    def pause(self):
        if self.running:
            self.saved = self.remaining
            self.deadline = None

    def poll(self):
        if self.running and self.remaining <= 0:
            self.saved = 0
            self.deadline = None
            self.finished = True
            return True
        return False
