"""Bounded HTTP throughput measurements; worker never calls Tk APIs."""
import statistics
import time
import urllib.error
import urllib.request
import uuid

BASE = 'https://speed.cloudflare.com'
PROFILES = {'快速测试': (10_000_000, 4_000_000), '标准测试': (50_000_000, 16_000_000)}

class Cancelled(Exception):
    pass

def check(stop):
    if stop.is_set():
        raise Cancelled()

def request(path, body=None):
    return urllib.request.Request(BASE + path, data=body, headers={
        'User-Agent': 'UtilityWorkbench/1.3', 'Cache-Control': 'no-cache',
        'Accept-Encoding': 'identity', 'Content-Type': 'application/octet-stream',
    })

def download(size, stop, on_chunk):
    check(stop)
    with urllib.request.urlopen(request(f'/__down?bytes={size}&nonce={uuid.uuid4().hex}'), timeout=5) as response:
        if response.status != 200:
            raise RuntimeError(f'测速服务返回 HTTP {response.status}')
        received = 0
        while received < size:
            check(stop)
            chunk = response.read1(min(65536, size - received))
            if not chunk:
                raise RuntimeError('下载响应提前结束，请重试')
            received += len(chunk)
            on_chunk(len(chunk))
        return received

def measure(stop, emit, profile='快速测试'):
    """Emit stage/metric/sample/progress/terminal events. Limits include payload only."""
    used = 0
    try:
        down_limit, up_limit = PROFILES[profile]
        emit('stage', '正在测量 HTTP 延迟…')
        latency = []
        for i in range(3):
            check(stop)
            started = time.perf_counter()
            download(1, stop, lambda n: None)
            latency.append((time.perf_counter() - started) * 1000)
            used += 1
            emit('progress', (i + 1) / 3 * .12)
        emit('metric', ('latency', statistics.median(latency)))
        for phase, limit, offset in [('download', down_limit, .12), ('upload', up_limit, .56)]:
            check(stop)
            emit('stage', '正在测试下载速度…' if phase == 'download' else '正在测试上传速度…')
            started = time.perf_counter()
            total = 0
            last_update = started

            def update(count):
                nonlocal total, used, last_update
                total += count
                used += count
                now = time.perf_counter()
                if now - last_update >= .15:
                    emit('sample', (phase, total * 8 / max(now - started, .001) / 1_000_000))
                    emit('progress', offset + .44 * total / limit)
                    last_update = now

            while total < limit and time.perf_counter() - started < 10:
                check(stop)
                size = min(1_000_000, limit - total)
                if phase == 'download':
                    download(size, stop, update)
                else:
                    # Random bytes avoid compressibility; bounded requests allow cancellation.
                    import os
                    payload = os.urandom(size)
                    with urllib.request.urlopen(request('/__up', payload), timeout=5) as response:
                        if response.status != 200:
                            raise RuntimeError(f'测速服务返回 HTTP {response.status}')
                        response.read(65536)
                    check(stop)
                    update(size)
            check(stop)
            elapsed = time.perf_counter() - started
            if not total:
                raise RuntimeError('未收到有效测速数据')
            speed = total * 8 / max(elapsed, .001) / 1_000_000
            emit('metric', (phase, speed))
            emit('sample', (phase, speed))
            emit('progress', offset + .44)
        emit('done', used)
    except Cancelled:
        emit('cancelled', used)
    except Exception as exc:
        if stop.is_set():
            emit('cancelled', used)
        else:
            emit('error', f'测速失败：{exc}。请检查网络、代理或稍后重试。')
