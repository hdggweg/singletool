import unittest
from datetime import datetime, timezone
from timing import Stopwatch, Countdown, city_time, duration_text

class TimeTests(unittest.TestCase):
    def setUp(self): self.now = 0
    def clock(self): return self.now

    def test_stopwatch_pause_resume_laps_reset(self):
        timer = Stopwatch(self.clock)
        timer.start()
        self.now = 2
        self.assertEqual(timer.lap(), (2,2))
        timer.pause()
        self.now = 100
        self.assertEqual(timer.elapsed,2)
        timer.start()
        self.now = 103
        self.assertEqual(timer.lap(),(3,5))
        timer.reset()
        self.assertEqual(timer.elapsed,0)
        self.assertEqual(timer.laps,[])

    def test_countdown_resume_and_notify_once_after_large_jump(self):
        timer = Countdown(self.clock)
        timer.start(10)
        self.now = 4
        timer.pause()
        self.now = 100
        self.assertEqual(timer.remaining,6)
        timer.start()
        self.now = 1000
        self.assertTrue(timer.poll())
        self.assertFalse(timer.poll())
        self.assertEqual(timer.remaining,0)
        self.assertFalse(timer.running)
        timer.start(5)
        timer.reset()
        self.assertFalse(timer.poll())

    def test_countdown_validation_and_rounding(self):
        timer = Countdown(self.clock)
        for value in [0,-1,360000]:
            with self.assertRaises(ValueError): timer.start(value)
        self.assertEqual(duration_text(.1), '00:00:01')
        self.assertEqual(duration_text(3661.125,True), '01:01:01.125')

    def test_new_york_dst_and_calendar_day(self):
        winter = city_time('纽约', datetime(2026,1,1,2,tzinfo=timezone.utc))
        summer = city_time('纽约', datetime(2026,7,1,2,tzinfo=timezone.utc))
        self.assertEqual(winter.strftime('%Y-%m-%d %H:%M %z'), '2025-12-31 21:00 -0500')
        self.assertEqual(summer.strftime('%H:%M %z'), '22:00 -0400')
        india = city_time('新德里', datetime(2026,1,1,tzinfo=timezone.utc))
        self.assertEqual(india.strftime('%H:%M %z'), '05:30 +0530')

if __name__ == '__main__': unittest.main()
