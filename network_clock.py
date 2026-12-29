"""Read-only SNTP time for displayed clocks; never changes the OS clock.

Packet validation follows RFC 5905. Each response must echo our request's
transmit timestamp; connected UDP sockets also restrict the response peer.
"""
from dataclasses import dataclass
import datetime as dt
import email.utils
import queue
import socket
import struct
import threading
import time
import urllib.parse
import urllib.request

SERVERS = (
    'ntp.aliyun.com',
    'ntp.tencent.com',
    'time.cloudflare.com',
    'time.windows.com',
    'pool.ntp.org',
)
HTTP_DATE_URLS = (
    'https://www.cloudflare.com',
    'https://www.baidu.com',
    'https://www.microsoft.com',
)
NTP_EPOCH = 2208988800
ERA = 2**32
MAX_SAMPLE_AGE = 1200


@dataclass(frozen=True)
class TimeSample:
    epoch: float
    received: float
    server: str
    delay: float


def decode_timestamp(raw, reference):
    seconds, fraction = struct.unpack('!II', raw)
    base = seconds - NTP_EPOCH + fraction / ERA
    # Unfold the 2036 rollover into the era nearest the local calendar.
    return base + round((reference - base) / ERA) * ERA


def parse_response(packet, token, elapsed, received, server, reference):
    if len(packet) < 48:
        raise ValueError('授时响应不完整')
    leap, version, mode = packet[0] >> 6, (packet[0] >> 3) & 7, packet[0] & 7
    if leap == 3 or version not in (3, 4) or mode != 4 or not 1 <= packet[1] <= 15:
        raise ValueError('授时服务器未同步或响应无效')
    if packet[24:32] != token or packet[32:40] == bytes(8) or packet[40:48] == bytes(8):
        raise ValueError('授时响应与请求不匹配')
    arrived = decode_timestamp(packet[32:40], reference)
    departed = decode_timestamp(packet[40:48], reference)
    processing = departed - arrived
    if not 0 <= processing <= elapsed + .01 or not 0 <= elapsed <= 3:
        raise ValueError('授时响应延迟异常')
    delay = max(0, elapsed - processing)
    return TimeSample(departed + delay / 2, received, server, delay)


def _query_address(server, endpoint):
    family, kind, protocol, address = endpoint
    with socket.socket(family, kind, protocol) as stream:
        stream.settimeout(1.5)
        stream.connect(address)
        reference = time.time()
        stamp = reference + NTP_EPOCH
        seconds = int(stamp)
        token = struct.pack('!II', seconds % ERA, int((stamp - seconds) * ERA))
        packet = bytearray(48)
        packet[0] = 0x23  # NTPv4, client mode
        packet[40:48] = token
        started = time.monotonic()
        stream.send(packet)
        response = stream.recv(512)
        received = time.monotonic()
        return parse_response(response, token, received-started, received, server, reference)


def _first_success(items, query, timeout):
    events = queue.Queue()
    deadline = time.monotonic() + timeout
    def worker(item):
        try: events.put(query(item))
        except Exception: events.put(None)
    for item in items:
        threading.Thread(target=worker, args=(item,), daemon=True).start()
    for _ in items:
        try: sample = events.get(timeout=max(0, deadline-time.monotonic()))
        except queue.Empty: break
        if sample is not None: return sample
    return None


def query_server(server):
    # Resolve off the UI thread, then try every distinct IPv4/IPv6 endpoint.
    # Parallel attempts prevent unreachable addresses from delaying viable ones.
    addresses = socket.getaddrinfo(server, 123, type=socket.SOCK_DGRAM)
    endpoints = list(dict.fromkeys((family, kind, protocol, address)
                                  for family, kind, protocol, _, address in addresses))
    sample = _first_success(endpoints, lambda endpoint: _query_address(server, endpoint), 2)
    if sample is not None: return sample
    raise RuntimeError('授时服务不可用：' + server)


def _best_sample(items, query, timeout, grace=0.25):
    events = queue.Queue()
    deadline = time.monotonic() + timeout
    samples = []

    def worker(item):
        try:
            events.put(query(item))
        except Exception:
            events.put(None)

    for item in items:
        threading.Thread(target=worker, args=(item,), daemon=True).start()

    for _ in items:
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            break
        try:
            sample = events.get(timeout=remaining)
        except queue.Empty:
            break
        if sample is not None:
            samples.append(sample)
            if len(samples) == 1 and grace > 0:
                # Wait briefly after the first reply to prefer a lower-RTT server.
                deadline = min(deadline, time.monotonic() + grace)
    if not samples:
        return None
    return min(samples, key=lambda s: s.delay)


def _query_http_date(url, timeout=3):
    req = urllib.request.Request(url, method='HEAD', headers={'User-Agent': 'lzk-workbench-clock/1.0'})
    started = time.monotonic()
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        received = time.monotonic()
        date_header = resp.headers.get('Date')
    if not date_header:
        raise ValueError('响应缺少 Date 头')
    parsed = email.utils.parsedate_to_datetime(date_header)
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=dt.timezone.utc)
    delay = max(0.0, received - started)
    if delay > timeout + 1:
        raise ValueError('HTTP 校时延迟异常')
    host = urllib.parse.urlparse(url).hostname or url
    return TimeSample(parsed.timestamp() + delay / 2, received, f'HTTPS {host}', delay)


def fetch_http_time(urls=HTTP_DATE_URLS, query=_query_http_date, timeout=3, grace=0.25):
    sample = _best_sample(urls, query, timeout, grace=grace)
    if sample is not None:
        return sample
    raise RuntimeError('HTTP 校时不可用')


def fetch_network_time(servers=SERVERS, query=query_server, timeout=5, grace=0.25, http_fallback=None):
    sample = _best_sample(servers, query, timeout, grace=grace)
    if sample is not None:
        return sample
    use_http = (query is query_server) if http_fallback is None else bool(http_fallback)
    if use_http:
        try:
            return fetch_http_time(timeout=min(3, max(1, timeout)), grace=grace)
        except Exception:
            pass
    raise RuntimeError('联网校时失败，已使用电脑时间')


class NetworkClock:
    def __init__(self, fetch=fetch_network_time, monotonic=time.monotonic, wall=time.time):
        self.fetch, self.monotonic, self.wall = fetch, monotonic, wall
        self.sample = None
        self.pending = False
        self.message = '电脑时间 · 等待联网校时'
        self.next_sync = 0
        self.events = queue.Queue()

    def now(self):
        now = self.monotonic()
        if self.sample is not None and 0 <= now-self.sample.received < MAX_SAMPLE_AGE:
            epoch = self.sample.epoch + now-self.sample.received
        else:
            epoch = self.wall()
        return dt.datetime.fromtimestamp(epoch, dt.timezone.utc)

    def start_sync(self):
        if self.pending: return False
        if self.sample is not None and not 0 <= self.monotonic()-self.sample.received < MAX_SAMPLE_AGE:
            self.sample = None
        self.pending = True
        self.started = self.monotonic()
        self.message = '正在联网校时… · ' + ('暂用已校准时间' if self.sample else '暂用电脑时间')
        self.events = events = queue.Queue()
        def worker():
            try: events.put(self.fetch())
            except Exception: events.put(None)
        threading.Thread(target=worker, daemon=True).start()
        return True

    def poll(self):
        now = self.monotonic()
        if self.sample is not None and not 0 <= now-self.sample.received < MAX_SAMPLE_AGE:
            self.sample = None
            self.message = '电脑时间 · 网络时间已过期，正在重新校时'
            self.next_sync = 0
        if not self.pending: return
        try: sample = self.events.get_nowait()
        except queue.Empty:
            if self.monotonic()-self.started < 7: return
            sample = None
        self.pending = False
        # A response can sit in the queue throughout sleep/hibernation. Check
        # it on arrival at the UI, before ever labeling it as network time.
        if sample is not None and not 0 <= now-sample.received < MAX_SAMPLE_AGE:
            self.sample = None
            self.next_sync = now
            self.message = '电脑时间 · 校时结果已失效，正在重新校时'
            return
        self.sample = sample
        self.next_sync = now + (600 if sample else 60)
        if sample is None:
            self.message = '电脑时间 · 联网校时失败，1 分钟后自动重试'
        else:
            local = self.now().astimezone()
            rtt_ms = max(0, round(sample.delay * 1000))
            precision_note = ' · 回退精度约 1 秒' if sample.server.startswith('HTTPS ') else ''
            self.message = f'网络时间 · {sample.server} · 延迟 {rtt_ms} ms{precision_note} · 校准于 {local:%H:%M:%S}'
