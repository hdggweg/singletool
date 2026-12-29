import unittest
from types import SimpleNamespace
from unittest.mock import Mock
from time_tools import TimeTools
from timing import Stopwatch


class StopwatchRenderingTests(unittest.TestCase):
    def test_hidden_timer_keeps_time_without_drawing_then_resyncs(self):
        now=[0]
        timer=Stopwatch(lambda:now[0]);timer.start()
        display=Mock();display.winfo_ismapped.return_value=False
        owner=SimpleNamespace(stopwatch=timer,stopwatch_display=display,state=lambda:'normal')
        owner.render_stopwatch=lambda:TimeTools.render_stopwatch(owner)
        owner.after=Mock();owner.stopwatch_tick=Mock()
        now[0]=15
        TimeTools.stopwatch_tick(owner)
        display.configure.assert_not_called()
        owner.after.assert_called_once_with(250,owner.stopwatch_tick)
        self.assertEqual(timer.elapsed,15)
        display.winfo_ismapped.return_value=True
        display.cget.return_value='00:00:00.000'
        TimeTools.stopwatch_tick(owner)
        display.configure.assert_called_once_with(text='00:00:15.000')
        owner.after.assert_called_with(50,owner.stopwatch_tick)

    def test_idle_and_minimized_do_not_redraw(self):
        display=Mock();display.winfo_ismapped.return_value=True
        display.cget.return_value='00:00:00.000'
        owner=SimpleNamespace(stopwatch=Stopwatch(),stopwatch_display=display,state=lambda:'normal')
        TimeTools.render_stopwatch(owner)
        display.configure.assert_not_called()
        owner.state=lambda:'iconic'
        display.cget.return_value='old text'
        self.assertFalse(TimeTools.render_stopwatch(owner))
        display.configure.assert_not_called()
