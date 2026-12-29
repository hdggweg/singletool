import datetime as dt
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import core

class CoreTests(unittest.TestCase):
    def test_custom_backup_location_persists_and_worker_uses_it(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            data = root / 'app-data'
            custom = root / '自定义备份 with spaces'
            hosts = root / 'hosts'
            original = b'# existing hosts\n'
            hosts.write_bytes(original)
            with patch('core.DATA', data):
                self.assertEqual(core.get_backup_directory(), data / 'backups')
                core.set_backup_directory(custom)
                self.assertEqual(core.get_backup_directory(), custom)
                job = core.prepare_hosts_job('127.0.0.1 test.local\n', original)
            # The elevated account can have a different application data path.
            with patch('core.DATA', root / 'admin-data'), patch('core.HOSTS', hosts), patch('core.run'):
                core.hosts_worker(job)
            result = json.loads((job / 'result.json').read_text())
            self.assertTrue(result['ok'])
            self.assertEqual(Path(result['backup']).parent, custom)
            self.assertEqual(Path(result['backup']).read_bytes(), original)

    def test_unwritable_location_preserves_setting_and_stops_backup(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            with patch('core.DATA', root / 'data'):
                previous = core.set_backup_directory(root / 'valid')
                with patch('core.tempfile.NamedTemporaryFile', side_effect=PermissionError('denied')):
                    with self.assertRaises(PermissionError): core.set_backup_directory(root / 'denied')
                self.assertEqual(core.get_backup_directory(), previous)
                with patch.object(Path, 'write_bytes', side_effect=PermissionError('disk unavailable')):
                    with self.assertRaises(PermissionError): core.prepare_hosts_job('', b'original')

    def test_next_day(self):
        now = dt.datetime(2026, 11, 4, 23, 30)
        self.assertEqual(core.target_time(22, 0, now), dt.datetime(2026, 11, 5, 22, 0))

    def test_target_time_preserves_seconds_and_rolls_only_if_past(self):
        now = dt.datetime(2026,11,4,23,59,30)
        self.assertEqual(core.target_time(23,59,now,second=45), dt.datetime(2026,11,4,23,59,45))
        self.assertEqual(core.target_time(23,59,now,second=29), dt.datetime(2026,11,5,23,59,29))
        self.assertEqual(core.target_time(0,0,now,second=1), dt.datetime(2026,11,5,0,0,1))

    def test_validation(self):
        core.validate_hosts('# comment\n127.0.0.1 test.local\n::1 localhost')
        for text in ['999.1.1.1 bad', '127.0.0.1', '127.0.0.1 https://bad']:
            with self.assertRaises(ValueError): core.validate_hosts(text)

    def test_hosts_names_reject_invalid_tokens_and_keep_local_aliases(self):
        core.validate_hosts('127.0.0.1 localhost my_pc api.example.com. xn--fiqs8s.cn # aliases\n::1 ipv6-localhost')
        for name in ['*', 'bad?domain', '-', 'bad\x00domain', 'a..b', '-host', 'host-',
                     'a'*64+'.com', '.example.com', '中文域名.cn', 'a.'*127+'com']:
            with self.subTest(name=name), self.assertRaises(ValueError):
                core.validate_hosts('127.0.0.1 '+name)
        with self.assertRaises(ValueError):core.validate_hosts('fe80::1%3 local')

    def test_failed_hosts_write_recovers_original_bytes(self):
        for failure in ['partial', 'short', 'verify', 'flush']:
            with self.subTest(failure=failure), tempfile.TemporaryDirectory() as temp:
                root=Path(temp);hosts=root/'hosts'
                original=b'# original\r\n127.0.0.1 old.local\r\n'
                hosts.write_bytes(original);identity=hosts.stat().st_ino
                with patch('core.DATA',root/'data'):
                    job=core.prepare_hosts_job('127.0.0.1 new.local\n',original)
                real_open=Path.open
                class FaultyStream:
                    def __init__(self):self.stream=real_open(hosts,'r+b');self.writes=0;self.reads=0
                    def __enter__(self):return self
                    def __exit__(self,*args):self.stream.close()
                    def __getattr__(self,name):return getattr(self.stream,name)
                    def write(self,value):
                        self.writes+=1
                        if self.writes==1 and failure in ('partial','short'):
                            self.stream.write(value[:7]);self.stream.flush()
                            if failure=='partial':raise OSError('simulated partial write')
                            return 7
                        return self.stream.write(value)
                    def read(self):
                        self.reads+=1
                        if failure=='verify' and self.reads==2:return b'corrupt'
                        return self.stream.read()
                    def flush(self):
                        if failure=='flush' and self.writes==1:raise OSError('simulated flush failure')
                        return self.stream.flush()
                def opened(path,*args,**kwargs):
                    if path==hosts and args and args[0]=='r+b':return FaultyStream()
                    return real_open(path,*args,**kwargs)
                with patch('core.HOSTS',hosts),patch.object(Path,'open',opened),patch('core.run') as run:
                    core.hosts_worker(job)
                    run.assert_not_called()
                result=json.loads((job/'result.json').read_text())
                self.assertFalse(result['ok']);self.assertIn('已自动恢复',result['error'])
                self.assertEqual(hosts.read_bytes(),original)
                self.assertEqual(hosts.stat().st_ino,identity)
                self.assertEqual(Path(result['backup']).read_bytes(),original)

    def test_recovery_failure_reports_retained_backup(self):
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp);hosts=root/'hosts';original=b'# original\n'
            hosts.write_bytes(original)
            with patch('core.DATA',root/'data'):
                job=core.prepare_hosts_job('127.0.0.1 new.local\n',original)
            with patch('core.HOSTS',hosts),patch('core.os.fsync',side_effect=OSError('disk unavailable')),patch('core.run'):
                core.hosts_worker(job)
            result=json.loads((job/'result.json').read_text())
            self.assertFalse(result['ok']);self.assertIn('自动恢复也失败',result['error'])
            self.assertIn(result['backup'],result['error'])
            self.assertEqual(Path(result['backup']).read_bytes(),original)

    def test_commands_without_real_shutdown(self):
        with patch('core.run') as run:
            core.schedule(60)
            self.assertEqual(run.call_args.args[0][0:4], ['shutdown.exe', '/s', '/t', '60'])
            core.cancel()
            run.assert_called_with(['shutdown.exe', '/a'])
        with self.assertRaises(ValueError): core.schedule(0)

    def test_backup_and_conflict(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            hosts = root / 'hosts'
            original = b'# original\n127.0.0.1 old.local\n'
            hosts.write_bytes(original)
            job = root / 'job'
            job.mkdir()
            request = {'content': '127.0.0.1 new.local\n', 'expected': original.hex()}
            (job / 'request.json').write_text(json.dumps(request))
            with patch('core.HOSTS', hosts), patch('core.DATA', root), patch('core.run'):
                core.hosts_worker(job)
                result = json.loads((job / 'result.json').read_text())
                self.assertTrue(result['ok'])
                self.assertEqual(Path(result['backup']).read_bytes(), original)
                core.hosts_worker(job)
                self.assertFalse(json.loads((job / 'result.json').read_text())['ok'])
                self.assertIn(b'new.local', hosts.read_bytes())

    def test_response_and_backup_keep_user_created_files(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            hosts = root / 'hosts'
            hosts.write_bytes(b'# original\n')
            backups = root / 'backups'
            backups.mkdir()
            backup = backups / 'user.hosts'
            backup.write_bytes(hosts.read_bytes())
            job = root / 'job'
            job.mkdir()
            response = job / 'result.json'
            response.write_text('')
            identity = response.stat().st_ino
            backup_identity = backup.stat().st_ino
            (job / 'request.json').write_text(json.dumps({'content': '127.0.0.1 test.local\n', 'expected': hosts.read_bytes().hex(), 'backup': str(backup)}))
            with patch('core.DATA', root), patch('core.HOSTS', hosts), patch('core.run'):
                core.hosts_worker(job)
            self.assertTrue(json.loads(response.read_text())['ok'])
            self.assertEqual(response.stat().st_ino, identity)
            self.assertEqual(backup.stat().st_ino, backup_identity)
            self.assertEqual(backup.read_bytes(), b'# original\n')

if __name__ == '__main__': unittest.main()
