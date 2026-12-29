import threading
import unittest
from unittest.mock import patch
from urllib.parse import parse_qs, urlparse
import network_speed as speed

class Response:
    status = 200
    def __init__(self, size): self.remaining = size
    def __enter__(self): return self
    def __exit__(self, *args): pass
    def read1(self, count):
        count = min(count, self.remaining)
        self.remaining -= count
        return b'x' * count
    def read(self, count): return b''

class SpeedTests(unittest.TestCase):
    def test_limits_and_completed_metrics(self):
        transferred = {'download': 0, 'upload': 0}
        def open_request(request, timeout):
            if request.data is not None:
                transferred['upload'] += len(request.data)
                return Response(0)
            size = int(parse_qs(urlparse(request.full_url).query)['bytes'][0])
            transferred['download'] += size
            return Response(size)
        events = []
        with patch('network_speed.urllib.request.urlopen', side_effect=open_request):
            speed.measure(threading.Event(), lambda *event: events.append(event))
        self.assertEqual(transferred, {'download': 10_000_003, 'upload': 4_000_000})
        self.assertEqual(events[-1], ('done', 14_000_003))
        self.assertEqual({data[0] for kind, data in events if kind == 'metric'}, {'latency','download','upload'})

    def test_cancellation_during_download_stops_following_requests(self):
        stop = threading.Event()
        with patch('network_speed.urllib.request.urlopen', return_value=Response(1_000_000)) as open_request:
            def received(count): stop.set()
            with self.assertRaises(speed.Cancelled): speed.download(1_000_000, stop, received)
            self.assertEqual(open_request.call_count, 1)

    def test_failure_does_not_report_success(self):
        events = []
        with patch('network_speed.urllib.request.urlopen', side_effect=TimeoutError('timeout')):
            speed.measure(threading.Event(), lambda *event: events.append(event))
        self.assertEqual(events[-1][0], 'error')
        self.assertFalse(any(kind == 'done' for kind, _ in events))

    def test_truncated_response_is_rejected(self):
        with patch('network_speed.urllib.request.urlopen', return_value=Response(3)):
            with self.assertRaises(RuntimeError): speed.download(10, threading.Event(), lambda n: None)

if __name__ == '__main__': unittest.main()
