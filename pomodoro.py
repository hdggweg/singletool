"""Session-only Pomodoro state machine, independent from the desktop UI."""
import time
from timing import Countdown

class Pomodoro:
    def __init__(self,clock=time.monotonic):
        self.clock=clock
        self.durations={'专注':1500,'短休息':300,'长休息':900}
        self.rounds=4
        self.timer=Countdown(clock)
        self.reset()

    def configure(self,focus,short,long,rounds):
        if any(not 1<=value<=10800 for value in (focus,short,long)) or not 1<=rounds<=12:
            raise ValueError('时长须为 1 秒到 180 分钟，长休息间隔须为 1–12 轮')
        if self.phase_started or self.completed or self.stage!='专注':raise ValueError('请先重置番茄钟再修改设置')
        self.durations={'专注':focus,'短休息':short,'长休息':long};self.rounds=rounds
        self.prepare('专注')

    def prepare(self,stage):
        self.stage=stage;self.phase_started=False
        self.timer.reset();self.timer.saved=self.durations[stage]

    def reset(self):
        self.completed=0;self.focus_credit=0
        self.prepare('专注')

    @property
    def running(self):return self.timer.running
    @property
    def remaining(self):return self.timer.remaining
    @property
    def focused_seconds(self):
        return self.focus_credit+(self.durations['专注']-self.remaining if self.stage=='专注' and self.phase_started else 0)

    def start(self):
        self.timer.start();self.phase_started=True

    def pause(self,auto=False):
        was_running=self.running
        self.timer.pause()
        if was_running and self.remaining<=0:return self.advance(True,auto)
        return None

    def advance(self,finished,auto=False):
        previous=self.stage
        if previous=='专注':
            if self.phase_started:self.focus_credit+=self.durations['专注']-self.remaining
            if finished:self.completed+=1
            next_stage='长休息' if finished and self.completed%self.rounds==0 else '短休息'
        else:next_stage='专注'
        self.prepare(next_stage)
        if auto:self.start()
        return previous

    def poll(self,auto=False):
        if self.running and self.remaining<=0:
            return self.advance(True,auto)
        return None

    def skip(self,auto=False):return self.advance(False,auto)
