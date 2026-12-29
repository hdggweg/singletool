import unittest
from pomodoro import Pomodoro

class PomodoroTests(unittest.TestCase):
    def setUp(self):
        self.now=0;self.p=Pomodoro(lambda:self.now);self.p.configure(60,15,30,2)

    def test_cycle_and_long_break(self):
        self.p.start();self.now=60
        self.assertEqual(self.p.poll(),'专注');self.assertEqual(self.p.completed,1)
        self.assertEqual(self.p.stage,'短休息');self.assertFalse(self.p.running)
        self.p.start();self.now+=15;self.p.poll();self.p.start();self.now+=60;self.p.poll()
        self.assertEqual(self.p.stage,'长休息');self.assertEqual(self.p.completed,2)
        self.assertEqual(self.p.focused_seconds,120)

    def test_pause_resume_and_skips_do_not_count_completed(self):
        self.p.start();self.now=20;self.p.pause();self.now=100
        self.assertEqual(self.p.remaining,40)
        self.p.start();self.now=105;self.p.skip()
        self.assertEqual(self.p.completed,0);self.assertEqual(self.p.focused_seconds,25)
        self.assertEqual(self.p.stage,'短休息');self.p.skip();self.assertEqual(self.p.stage,'专注')

    def test_late_wakeup_finishes_only_one_phase(self):
        self.p.start();self.now=3600
        self.assertEqual(self.p.poll(True),'专注');self.assertEqual(self.p.completed,1)
        self.assertEqual(self.p.remaining,15);self.assertTrue(self.p.running)
        self.assertIsNone(self.p.poll(True))
        self.p.reset();self.assertEqual(self.p.completed,0);self.assertFalse(self.p.running)

    def test_validation(self):
        for args in [(0,15,30,2),(60,15,30,0),(60,15,30,13)]:
            with self.assertRaises(ValueError):self.p.configure(*args)

    def test_pause_exactly_at_deadline_completes_phase(self):
        self.p.start();self.now=60
        self.assertEqual(self.p.pause(),'专注')
        self.assertEqual(self.p.completed,1)
        self.assertEqual(self.p.remaining,15)
        self.assertIsNone(self.p.poll())

if __name__=='__main__':unittest.main()
