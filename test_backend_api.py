import unittest
from backend_api import WorkbenchApi, TOOLS, APP_VERSION


class BackendApiTests(unittest.TestCase):
    def test_bootstrap_and_tool_search(self):
        api = WorkbenchApi()
        boot = api.bootstrap()
        self.assertEqual(boot['version'], APP_VERSION)
        self.assertEqual(len(boot['tools']), len(TOOLS))
        self.assertIn('玻璃磨砂', boot['theme_order'])
        self.assertIn('暗夜磨砂', boot['theme_order'])

        res = api.search_tools('fanqie')
        self.assertEqual(res['builders'][0], 'time_page')
        self.assertEqual(res['suggested_time_tab'], '番茄钟')

    def test_shortcuts_and_qr_generation(self):
        api = WorkbenchApi()
        sc = api.search_shortcuts('jietu', '全部分类')
        self.assertGreater(sc['count'], 0)

        qr = api.qr_generate('https://example.com')
        self.assertTrue(qr['ok'])
        self.assertTrue(qr['data_url'].startswith('data:image/png;base64,'))

    def test_lottery_workflow_and_preset_tracking(self):
        api = WorkbenchApi()
        payload = {
            'mode': '数字抽奖',
            'start': '1',
            'end': '20',
            'pad_zero': True,
            'count': '5',
            'exclude': True,
            'event': '年会',
            'prize': '三等奖',
        }
        insp = api.lottery_inspect(payload)
        self.assertTrue(insp['prompt']['ready'])

        started = api.lottery_start(payload)
        self.assertTrue(started['ok'])
        self.assertEqual(len(started['preview']), 5)

        spun = api.lottery_spin()
        self.assertTrue(spun['ok'])
        self.assertEqual(api.number_lottery.rounds, 0)

        self.assertTrue(api.lottery_stop()['ok'])
        revealed = api.lottery_reveal(active_preset_index=0, sound=False)
        self.assertTrue(revealed['ok'])
        self.assertEqual(revealed['rounds'], 1)
        self.assertEqual(len(revealed['winners']), 5)
        self.assertEqual(revealed['presets'][0]['drawn'], 5)

    def test_wheel_lottery_flow(self):
        api = WorkbenchApi()
        payload = {
            'mode': '轮盘抽奖',
            'wheel_equal': True,
            'wheel_exclude': True,
            'wheel_rows': [{'name': '甲', 'weight': '10'}, {'name': '乙', 'weight': '30'}],
            'event': '幸运抽奖',
            'prize': '一等奖',
        }
        insp = api.lottery_inspect(payload)
        self.assertEqual(insp['pcts'], ['50.0%', '50.0%'])
        self.assertTrue(api.lottery_start(payload)['ok'])
        stop = api.lottery_stop()
        self.assertTrue(stop['ok'])
        self.assertIn(stop['target_name'], ('甲', '乙'))
        rev = api.lottery_reveal(active_preset_index=2, sound=False)
        self.assertTrue(rev['ok'])
        self.assertEqual(len(rev['winners']), 1)

    def test_close_guard(self):
        api = WorkbenchApi()
        self.assertIsNone(api.close_guard_reason())
        api.hosts_set_dirty(True)
        guard = api.close_guard_reason()
        self.assertIsNotNone(guard)
        self.assertFalse(guard['block'])
        api.hosts_set_dirty(False)
        api.diag_running = True
        self.assertTrue(api.close_guard_reason()['block'])

    def test_perf_snapshot_api(self):
        api = WorkbenchApi()
        res = api.perf_snapshot('memory')
        self.assertTrue(res['ok'])
        self.assertIn('cpu', res)
        self.assertIn('memory', res)
        self.assertIn('disks', res)
        self.assertIn('processes', res)

    def test_lottery_save_presets_validation(self):
        api = WorkbenchApi()
        self.assertFalse(api.lottery_save_presets('not-a-list')['ok'])
        self.assertFalse(api.lottery_save_presets(None)['ok'])
        self.assertFalse(api.lottery_save_presets(['bad-item'])['ok'])
        self.assertFalse(api.lottery_save_presets([{'name': '一等奖', 'count': 'abc'}])['ok'])
        self.assertFalse(api.lottery_save_presets([{'name': '一等奖', 'count': 0}])['ok'])
        ok = api.lottery_save_presets([{'name': '特等奖', 'count': 2, 'drawn': 'bad'}])
        self.assertTrue(ok['ok'])
        self.assertEqual(ok['presets'], [{'name': '特等奖', 'count': 2, 'drawn': 0}])

    def test_notify_close_guard_handles_disposed_window(self):
        import app

        wb = app.Workbench()

        class DisposedWindow:
            def evaluate_js(self, _script):
                raise RuntimeError('WebView2 disposed')

        wb.window = DisposedWindow()
        # Should swallow errors without raising during window shutdown.
        wb._notify_close_guard('{}')

    def test_clock_snapshot_milliseconds(self):
        import re
        api = WorkbenchApi()
        snap = api.clock_snapshot('本地时间', ['北京', 'UTC'])
        self.assertRegex(snap['analog']['digital'], r'^\d{2}:\d{2}:\d{2}\.\d{3}$')
        self.assertIsInstance(snap['analog']['base_ms'], int)
        self.assertEqual(len(snap['world']), 2)
        for card in snap['world']:
            self.assertRegex(card['time'], r'^\d{2}:\d{2}:\d{2}\.\d{3}$')
            self.assertIsInstance(card['base_ms'], int)

    def test_countdown_and_pomodoro_milliseconds(self):
        api = WorkbenchApi()
        cd = api.countdown_action('start', '0', '1', '30')
        self.assertTrue(cd['ok'])
        self.assertRegex(cd['display'], r'^\d{2}:\d{2}:\d{2}\.\d{3}$')
        api.countdown_action('reset')

        pm = api.pomo_action('start', '25', '5', '15', '4')
        self.assertTrue(pm['ok'])
        self.assertRegex(pm['display'], r'^\d{2}:\d{2}:\d{2}\.\d{3}$')
        api.pomo_action('reset')

    def test_language_selection_and_validation(self):
        import tempfile
        from pathlib import Path
        api = WorkbenchApi()
        with tempfile.TemporaryDirectory() as td:
            api.lang_path = Path(td) / 'language.json'
            self.assertEqual(api._load_language(), 'zh-CN')
            for code in ('zh-CN', 'zh-TW', 'ko', 'ja', 'en', 'fr', 'es', 'de', 'pt'):
                res = api.set_language(code)
                self.assertEqual(res['language'], code)
                self.assertEqual(api._load_language(), code)
            self.assertEqual(api.set_language('invalid-lang')['language'], 'zh-CN')

    def test_hidden_tools_and_last_tool(self):
        import tempfile
        from pathlib import Path
        api = WorkbenchApi()
        with tempfile.TemporaryDirectory() as td:
            api.prefs_path = Path(td) / 'prefs.json'
            api.recent_tools = []
            # Default landing page is perf_page (not shutdown_page)
            self.assertEqual(api._resolve_last_tool(), 'perf_page')
            res = api.save_hidden_tools(['perf_page', 'shutdown_page'])
            self.assertTrue(res['ok'])
            self.assertEqual(api._load_hidden_tools(), ['perf_page', 'shutdown_page'])
            # Must not allow hiding all tools
            all_builders = [t[3] for t in TOOLS]
            self.assertFalse(api.save_hidden_tools(all_builders)['ok'])

    def test_lottery_draft_persistence(self):
        import tempfile
        from pathlib import Path
        api = WorkbenchApi()
        with tempfile.TemporaryDirectory() as td:
            api.lottery_draft_path = Path(td) / 'lottery-draft.json'
            self.assertEqual(api.lottery_load_draft(), {})
            ok = api.lottery_save_draft({'names_text': 'Alice\nBob', 'event': 'Annual Party', 'count': '2'})
            self.assertTrue(ok['ok'])
            loaded = api.lottery_load_draft()
            self.assertEqual(loaded['names_text'], 'Alice\nBob')
            self.assertEqual(loaded['event'], 'Annual Party')

    def test_version_tuple_comparison(self):
        self.assertGreater(WorkbenchApi._version_tuple('v1.2.0'), WorkbenchApi._version_tuple('v1.1.1'))
        self.assertEqual(WorkbenchApi._version_tuple('v1.2.0'), WorkbenchApi._version_tuple('1.2.0'))

    def test_close_to_tray_and_tip_once(self):
        import tempfile
        from pathlib import Path
        api = WorkbenchApi()
        with tempfile.TemporaryDirectory() as td:
            api.prefs_path = Path(td) / 'prefs.json'
            self.assertTrue(api.get_close_to_tray())
            self.assertTrue(api.consume_tray_tip())
            self.assertFalse(api.consume_tray_tip())
            res = api.set_close_to_tray(False)
            self.assertTrue(res['ok'])
            self.assertFalse(api.get_close_to_tray())
