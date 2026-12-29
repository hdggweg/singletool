import queue
import socket
import struct
import threading
import unittest
from unittest.mock import patch
from network_clock import (NetworkClock, TimeSample, NTP_EPOCH, ERA,
                           parse_response, decode_timestamp, fetch_network_time, query_server)


def timestamp(epoch):
    value=epoch+NTP_EPOCH
    return struct.pack('!II',int(value)%ERA,int((value-int(value))*ERA))


class NetworkClockTests(unittest.TestCase):
    def packet(self, epoch=1800000000):
        packet=bytearray(48);packet[0]=0x24;packet[1]=2
        packet[24:32]=b'12345678'
        packet[32:40]=timestamp(epoch)
        packet[40:48]=timestamp(epoch+.01)
        return packet

    def test_response_accounts_for_network_delay(self):
        sample=parse_response(self.packet(),b'12345678',.11,10,'server',1800000000)
        self.assertAlmostEqual(sample.epoch,1800000000.06,places=5)
        self.assertAlmostEqual(sample.delay,.1,places=5)

    def test_invalid_or_unsynchronized_packets_are_rejected(self):
        samples=[bytes(10)]
        for index,value in [(0,0xe4),(0,0x23),(1,0),(1,16),(24,0),(32,0)]:
            packet=self.packet();packet[index]=value
            if index==32:packet[32:40]=bytes(8)
            samples.append(packet)
        for packet in samples:
            with self.subTest(packet=packet),self.assertRaises(ValueError):
                parse_response(packet,b'12345678',.11,10,'server',1800000000)
        with self.assertRaises(ValueError):
            parse_response(self.packet(),b'12345678',4,10,'server',1800000000)

    def test_2036_timestamp_rollover(self):
        for epoch in [1800000000,2200000000,2800000000]:
            self.assertAlmostEqual(decode_timestamp(timestamp(epoch+.25),epoch),epoch+.25)

    def test_failed_services_switch_to_working_service(self):
        sample=TimeSample(1800000000,10,'working',.05)
        def query(server):
            if server=='bad':raise OSError('unavailable')
            return sample
        self.assertEqual(fetch_network_time(('bad','working'),query),sample)
        with self.assertRaises(RuntimeError):fetch_network_time(('bad',),query)

    def test_fetch_deadline_bounds_a_stuck_resolver(self):
        release=threading.Event()
        def query(server):release.wait(1);return None
        try:
            with self.assertRaises(RuntimeError):fetch_network_time(('stuck',),query,timeout=.01)
        finally:release.set()

    def settle(self,clock):
        result=clock.events.get(timeout=1)
        clock.events.put(result);clock.poll()

    def test_network_time_ignores_system_clock_changes_and_falls_back_on_failure(self):
        now=[10];wall=[1700000000]
        sample=TimeSample(1800000000,10,'test',.05)
        clock=NetworkClock(fetch=lambda:sample,monotonic=lambda:now[0],wall=lambda:wall[0])
        self.assertEqual(clock.now().timestamp(),wall[0])
        clock.start_sync();self.settle(clock)
        now[0]=15;wall[0]+=3600
        self.assertEqual(clock.now().timestamp(),1800000005)
        self.assertIn('网络时间',clock.message)
        def fail():raise OSError('offline')
        clock.fetch=fail;clock.start_sync();self.settle(clock)
        self.assertEqual(clock.now().timestamp(),wall[0])
        self.assertIn('电脑时间',clock.message)
        self.assertEqual(clock.next_sync,75)

    def test_pending_sync_dedup_timeout_and_late_result(self):
        release=threading.Event();now=[10]
        sample=TimeSample(1800000000,10,'late',.05)
        def stuck():release.wait(1);return sample
        clock=NetworkClock(fetch=stuck,monotonic=lambda:now[0],wall=lambda:1700000000)
        try:
            self.assertTrue(clock.start_sync());self.assertFalse(clock.start_sync())
            old_events=clock.events
            now[0]=18;clock.poll()
            self.assertFalse(clock.pending);self.assertIsNone(clock.sample)
            clock.fetch=lambda:None
            clock.start_sync();self.settle(clock)
            release.set()
            old_events.get(timeout=1);clock.poll()
            self.assertIsNone(clock.sample)
        finally:release.set()

    def test_expired_network_sample_uses_computer_until_next_sync(self):
        clock=NetworkClock(monotonic=lambda:1210,wall=lambda:1700000000)
        clock.sample=TimeSample(1800000000,10,'expired',.05)
        self.assertEqual(clock.now().timestamp(),1700000000)
        clock.poll();self.assertIsNone(clock.sample)
        self.assertIn('电脑时间',clock.message)
        self.assertEqual(clock.next_sync,0)

    def test_queued_expired_response_never_reports_network_time(self):
        for received in [0,800,2001]:
            with self.subTest(received=received):
                clock=NetworkClock(monotonic=lambda:2000,wall=lambda:1700000000)
                clock.pending=True;clock.started=0
                clock.events.put(TimeSample(1800000000,received,'stale',.03))
                clock.poll()
                self.assertIsNone(clock.sample)
                self.assertFalse(clock.pending)
                self.assertTrue(clock.message.startswith('电脑时间'))
                self.assertEqual(clock.now().timestamp(),1700000000)
                self.assertEqual(clock.next_sync,2000)

    def test_delayed_but_valid_response_preserves_elapsed_time(self):
        clock=NetworkClock(monotonic=lambda:1199,wall=lambda:1700000000)
        clock.pending=True;clock.started=0
        clock.events.put(TimeSample(1800000000,0,'valid',.03))
        clock.poll()
        self.assertEqual(clock.now().timestamp(),1800001199)
        self.assertTrue(clock.message.startswith('网络时间'))

    def test_manual_sync_does_not_claim_expired_sample_is_in_use(self):
        clock=NetworkClock(fetch=lambda:None,monotonic=lambda:2000,wall=lambda:1700000000)
        clock.sample=TimeSample(1800000000,0,'stale',.03)
        clock.start_sync()
        self.assertIsNone(clock.sample)
        self.assertIn('暂用电脑时间',clock.message)
        self.settle(clock)

    def test_addresses_beyond_first_two_are_attempted_for_both_families(self):
        rows=[(socket.AF_INET6,socket.SOCK_DGRAM,17,'',('2001:db8::1',123,0,0)),
              (socket.AF_INET6,socket.SOCK_DGRAM,17,'',('2001:db8::2',123,0,0)),
              (socket.AF_INET,socket.SOCK_DGRAM,17,'',('192.0.2.1',123)),
              (socket.AF_INET6,socket.SOCK_DGRAM,17,'',('2001:db8::3',123,0,0))]
        sample=TimeSample(1800000000,10,'test',.03)
        for working in [rows[2][-1],rows[3][-1]]:
            with self.subTest(working=working):
                def query(server,endpoint):
                    if endpoint[-1]==working:return sample
                    raise OSError('unreachable')
                with patch('network_clock.socket.getaddrinfo',return_value=rows),patch('network_clock._query_address',side_effect=query):
                    self.assertEqual(query_server('test'),sample)

    def test_slow_first_address_does_not_block_viable_address(self):
        release=threading.Event();entered=threading.Event();finished=threading.Event()
        rows=[(socket.AF_INET6,socket.SOCK_DGRAM,17,'',('2001:db8::1',123,0,0)),
              (socket.AF_INET,socket.SOCK_DGRAM,17,'',('192.0.2.1',123))]
        sample=TimeSample(1800000000,10,'test',.03)
        def query(server,endpoint):
            if endpoint[0]==socket.AF_INET6:
                entered.set();release.wait(2);finished.set();raise OSError('unreachable')
            self.assertTrue(entered.wait(1))
            return sample
        try:
            with patch('network_clock.socket.getaddrinfo',return_value=rows),patch('network_clock._query_address',side_effect=query):
                self.assertEqual(query_server('test'),sample)
                self.assertFalse(finished.is_set())
        finally:release.set()

    def test_fetch_prefers_lowest_delay_sample_within_grace(self):
        high_rtt = TimeSample(1800000000, 10, 'high-rtt', 0.18)
        low_rtt = TimeSample(1800000000.01, 10, 'low-rtt', 0.02)

        def query(server):
            if server == 'slow-but-accurate':
                threading.Event().wait(0.04)
                return low_rtt
            return high_rtt

        best = fetch_network_time(('fast-noisy', 'slow-but-accurate'), query, timeout=1.0, grace=0.25)
        self.assertEqual(best, low_rtt)

    def test_poll_message_includes_rtt_ms(self):
        sample = TimeSample(1800000000, 10, 'ntp.aliyun.com', 0.023)
        clock = NetworkClock(fetch=lambda: sample, monotonic=lambda: 10, wall=lambda: 1700000000)
        clock.start_sync()
        self.settle(clock)
        self.assertIn('延迟 23 ms', clock.message)

    def test_http_fallback_when_all_ntp_fail(self):
        http_sample = TimeSample(1800000000, 10, 'HTTPS www.cloudflare.com', 0.12)

        def fail_ntp(_server):
            raise OSError('udp 123 blocked')

        with patch('network_clock.fetch_http_time', return_value=http_sample) as mock_http:
            res = fetch_network_time(('s1',), query=fail_ntp, timeout=0.5, http_fallback=True)
            self.assertEqual(res, http_sample)
            mock_http.assert_called_once()

        clock = NetworkClock(fetch=lambda: http_sample, monotonic=lambda: 10, wall=lambda: 1700000000)
        clock.start_sync()
        self.settle(clock)
        self.assertIn('HTTPS www.cloudflare.com', clock.message)
        self.assertIn('回退精度约 1 秒', clock.message)
