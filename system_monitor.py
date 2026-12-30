"""Universal Windows PC performance, temperature & hardware telemetry module.

Works across Intel, AMD, and NVIDIA GPUs and all Windows language editions
without requiring administrator privileges, while automatically enriching
data when optional sensors (NVIDIA SMI, elevated Storage/ACPI, or
LibreHardwareMonitor/OpenHardwareMonitor) are present.
"""
from __future__ import annotations

import json
import platform
import shutil
import socket
import subprocess
import threading
import time
from typing import Any

import psutil

# Prime psutil CPU counters at import time so first snapshot has real delta
try:
    psutil.cpu_percent(interval=None)
    psutil.cpu_percent(interval=None, percpu=True)
except Exception:
    pass

try:
    import winreg
except ImportError:  # pragma: no cover
    winreg = None

try:
    import win32pdh
except ImportError:  # pragma: no cover
    win32pdh = None

CREATE_NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0)

SMBIOS_MEM_TYPES = {
    20: "DDR",
    21: "DDR2",
    24: "DDR3",
    26: "DDR4",
    27: "LPDDR",
    28: "LPDDR2",
    29: "LPDDR3",
    30: "LPDDR4",
    34: "DDR5",
    35: "LPDDR5",
}

LEGACY_MEM_TYPES = {
    20: "DDR",
    21: "DDR2",
    24: "DDR3",
    26: "DDR4",
}

PLACEHOLDER_STRINGS = {
    "",
    "unknown",
    "none",
    "0000",
    "00000000",
    "n/a",
    "not specified",
    "to be filled by o.e.m.",
    "default string",
    "undefined",
}


def clean_hw_text(val: Any, fallback: str = "") -> str:
    s = " ".join(str(val or "").split()).strip()
    if s.lower() in PLACEHOLDER_STRINGS:
        return fallback
    return s


def format_bytes(num_bytes: float) -> str:
    val = max(0.0, float(num_bytes))
    for unit in ("B", "KB", "MB", "GB", "TB"):
        if val < 1024.0 or unit == "TB":
            if unit == "B":
                return f"{int(val)} B"
            return f"{val:.1f} {unit}" if val >= 10 else f"{val:.2f} {unit}"
        val /= 1024.0
    return f"{val:.1f} TB"


def format_rate(bytes_per_sec: float) -> str:
    val = max(0.0, float(bytes_per_sec))
    if val < 1024.0:
        return f"{int(val)} B/s"
    if val < 1024.0 * 1024.0:
        return f"{val / 1024.0:.1f} KB/s"
    return f"{val / (1024.0 * 1024.0):.2f} MB/s"


def format_uptime(seconds: float) -> str:
    total = max(0, int(seconds))
    days, rem = divmod(total, 86400)
    hours, rem = divmod(rem, 3600)
    mins, secs = divmod(rem, 60)
    if days > 0:
        return f"{days} 天 {hours} 小时 {mins} 分"
    if hours > 0:
        return f"{hours} 小时 {mins} 分"
    return f"{mins} 分 {secs} 秒"


def temperature_level(temp_c: float | None) -> str:
    if temp_c is None:
        return "unknown"
    if temp_c >= 80.0:
        return "hot"
    if temp_c >= 60.0:
        return "warm"
    return "cool"


def _read_registry_value(root, subkey: str, value_name: str) -> str:
    if winreg is None:
        return ""
    try:
        with winreg.OpenKey(root, subkey) as key:
            val, _ = winreg.QueryValueEx(key, value_name)
            return str(val).strip()
    except OSError:
        return ""


def detect_cpu_name() -> str:
    if winreg is not None:
        name = _read_registry_value(
            winreg.HKEY_LOCAL_MACHINE,
            r"HARDWARE\DESCRIPTION\System\CentralProcessor\0",
            "ProcessorNameString",
        )
        if name:
            return " ".join(name.split())
    proc = platform.processor()
    return proc.strip() if proc else "未知处理器"


def detect_gpu_name_registry() -> str:
    if winreg is None:
        return ""
    base = r"SYSTEM\CurrentControlSet\Control\Class\{4d36e968-e325-11ce-bfc1-08002be10318}"
    fallback = ""
    for idx in ("0000", "0001", "0002", "0003"):
        desc = clean_hw_text(_read_registry_value(winreg.HKEY_LOCAL_MACHINE, f"{base}\\{idx}", "DriverDesc"))
        if not desc:
            continue
        if "Basic Display" not in desc and "Remote Display" not in desc:
            return desc
        if not fallback:
            fallback = desc
    return fallback


def parse_nvidia_smi_output(text: str) -> dict[str, Any] | None:
    """Parse `nvidia-smi --query-gpu=name,utilization.gpu,memory.used,memory.total,temperature.gpu --format=csv,noheader,nounits`."""
    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line:
            continue
        parts = [p.strip() for p in line.split(",")]
        if len(parts) < 5:
            continue
        name = parts[0]
        try:
            util = float(parts[1])
        except ValueError:
            util = 0.0
        try:
            mem_used = float(parts[2])
            mem_total = float(parts[3])
        except ValueError:
            mem_used, mem_total = 0.0, 0.0
        try:
            temp = float(parts[4])
        except ValueError:
            temp = None
        mem_pct = (mem_used / mem_total * 100.0) if mem_total > 0 else 0.0
        return {
            "available": True,
            "source": "nvidia-smi",
            "name": name,
            "utilization": round(max(0.0, min(100.0, util)), 1),
            "memory_used_mb": int(round(mem_used)),
            "memory_total_mb": int(round(mem_total)),
            "memory_percent": round(mem_pct, 1),
            "temperature_c": int(round(temp)) if temp is not None else None,
        }
    return None


def parse_ram_hardware_json(raw_text: str) -> dict[str, Any]:
    """Parse PowerShell JSON output for Win32_PhysicalMemory + Win32_PhysicalMemoryArray."""
    default: dict[str, Any] = {
        "total_slots": None,
        "used_slots": 0,
        "memory_type": "",
        "speed_mhz": None,
        "modules": [],
    }
    if not raw_text or not raw_text.strip():
        return default
    try:
        data = json.loads(raw_text)
    except (json.JSONDecodeError, TypeError):
        return default
    if not isinstance(data, dict):
        return default

    raw_mods = data.get("modules") or []
    if isinstance(raw_mods, dict):
        raw_mods = [raw_mods]
    modules: list[dict[str, Any]] = []
    mem_type = ""
    speed_mhz = None
    for m in raw_mods:
        if not isinstance(m, dict):
            continue
        cap = int(m.get("Capacity") or 0)
        spd = m.get("ConfiguredClockSpeed") or m.get("Speed")
        try:
            spd_int = int(spd) if spd and int(spd) > 0 else None
        except (ValueError, TypeError):
            spd_int = None
        if spd_int and speed_mhz is None:
            speed_mhz = spd_int

        try:
            t_code = int(m.get("SMBIOSMemoryType") or 0)
        except (ValueError, TypeError):
            t_code = 0
        try:
            legacy_code = int(m.get("MemoryType") or 0)
        except (ValueError, TypeError):
            legacy_code = 0
        t_name = SMBIOS_MEM_TYPES.get(t_code) or LEGACY_MEM_TYPES.get(legacy_code) or ""
        if t_name and not mem_type:
            mem_type = t_name

        slot = clean_hw_text(m.get("DeviceLocator") or m.get("BankLabel"), "DIMM")
        mfr = clean_hw_text(m.get("Manufacturer"), "通用内存")
        part = clean_hw_text(m.get("PartNumber"), "")
        modules.append(
            {
                "slot": slot,
                "capacity_text": format_bytes(cap) if cap > 0 else "未知",
                "speed_mhz": spd_int,
                "type": t_name or mem_type or "RAM",
                "manufacturer": mfr,
                "part_number": part,
            }
        )

    total_slots = data.get("total_slots")
    try:
        total_slots = int(total_slots) if total_slots is not None and int(total_slots) > 0 else None
    except (ValueError, TypeError):
        total_slots = None
    if total_slots is not None and total_slots < len(modules):
        total_slots = len(modules)

    return {
        "total_slots": total_slots,
        "used_slots": len(modules),
        "memory_type": mem_type,
        "speed_mhz": speed_mhz,
        "modules": modules,
    }


def parse_gpu_controllers_json(raw_text: str) -> dict[str, Any]:
    """Parse PowerShell JSON output for Win32_VideoController."""
    default = {"names": [], "primary_name": "", "total_vram_mb": 0}
    if not raw_text or not raw_text.strip():
        return default
    try:
        data = json.loads(raw_text)
    except (json.JSONDecodeError, TypeError):
        return default
    items = [data] if isinstance(data, dict) else (data if isinstance(data, list) else [])
    names: list[str] = []
    max_vram = 0
    for item in items:
        if not isinstance(item, dict):
            continue
        name = clean_hw_text(item.get("Name"))
        if not name or "Basic Display" in name:
            continue
        names.append(name)
        try:
            ram = int(item.get("AdapterRAM") or 0)
            if ram > max_vram:
                max_vram = ram
        except (ValueError, TypeError):
            pass
    return {
        "names": names,
        "primary_name": names[0] if names else "",
        "total_vram_mb": int(round(max_vram / (1024 * 1024))) if max_vram > 0 else 0,
    }


def parse_extra_sensors_json(raw_text: str) -> list[dict[str, Any]]:
    """Parse optional temperature sensors from LibreHardwareMonitor/OpenHardwareMonitor/Storage/ACPI."""
    if not raw_text or not raw_text.strip():
        return []
    try:
        data = json.loads(raw_text)
    except (json.JSONDecodeError, TypeError):
        return []
    items = [data] if isinstance(data, dict) else (data if isinstance(data, list) else [])
    sensors: list[dict[str, Any]] = []
    for idx, item in enumerate(items):
        if not isinstance(item, dict):
            continue
        try:
            val = float(item.get("temp_c"))
        except (ValueError, TypeError):
            continue
        if not (1.0 <= val <= 125.0):
            continue
        name = clean_hw_text(item.get("name"), f"温度传感器 {idx + 1}")
        source = clean_hw_text(item.get("source"), "系统传感器")
        sensors.append(
            {
                "id": f"extra_{idx}",
                "name": name,
                "source": source,
                "temp_c": round(val, 1),
                "level": temperature_level(val),
            }
        )
    return sensors


class SystemMonitor:
    """Stateful, low-overhead, cross-vendor Windows system performance sampler."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._nvidia_smi = shutil.which("nvidia-smi")
        self._cpu_name = detect_cpu_name()
        self._reg_gpu_name = detect_gpu_name_registry()
        self._os_name = f"{platform.system()} {platform.release()} ({platform.machine()})"
        self._hostname = socket.gethostname()
        self._boot_time = psutil.boot_time()

        # Module import already primed psutil.cpu_percent; cache CPU readings to prevent <350ms Windows 0.0% glitch
        self._last_time = time.monotonic()
        self._last_cpu_at = 0.0
        self._last_cpu_total = 0.0
        self._last_cpu_per_core: list[float] = []
        self._last_disk = psutil.disk_io_counters()
        self._last_net = psutil.net_io_counters()

        # Process CPU cache (pid -> psutil.Process) & async/throttled caches
        self._proc_lock = threading.Lock()
        self._proc_cache: dict[int, psutil.Process] = {}
        self._cached_disks: list[dict[str, Any]] = []
        self._last_disks_at = 0.0
        self._cached_procs: list[dict[str, Any]] = []
        self._last_procs_at = 0.0
        self._last_procs_sort = "memory"
        self._procs_probing = False
        self._logical_cores = max(1, psutil.cpu_count(logical=True) or 1)
        self._physical_cores = psutil.cpu_count(logical=False) or self._logical_cores

        # Universal Windows PDH handles (language-independent via AddEnglishCounter)
        self._pdh_query = None
        self._pdh_tz_counter = None
        self._pdh_tz_high_prec = True
        self._pdh_gpu_util_counter = None
        self._pdh_gpu_vram_ded_counter = None
        self._pdh_gpu_vram_shr_counter = None
        self._pdh_lock = threading.Lock()
        self._pdh_tz_cache: list[dict[str, Any]] = []
        self._pdh_gpu_cache: dict[str, Any] = {
            "available": False,
            "utilization": None,
            "dedicated_mb": 0,
            "shared_mb": 0,
        }
        self._pdh_probing = False
        self._pdh_last_at = 0.0
        self._init_pdh_universal()

        # Cached NVIDIA GPU telemetry (optional enrichment)
        self._gpu_lock = threading.Lock()
        self._nvidia_cache: dict[str, Any] | None = None
        self._gpu_probing = False

        # Static hardware specs (RAM + GPU controllers, probed once in background)
        self._hw_lock = threading.Lock()
        self._ram_hw: dict[str, Any] = {
            "total_slots": None,
            "used_slots": 0,
            "memory_type": "",
            "speed_mhz": None,
            "modules": [],
        }
        self._gpu_hw: dict[str, Any] = {
            "names": [self._reg_gpu_name] if self._reg_gpu_name else [],
            "primary_name": self._reg_gpu_name,
            "total_vram_mb": 0,
        }

        # Optional extra temperature sensors (LHM/OHM/Storage/Elevated ACPI), throttled
        self._extra_temp_lock = threading.Lock()
        self._extra_temps: list[dict[str, Any]] = []
        self._extra_temp_probing = False
        self._last_extra_temp_at = 0.0

        self._trigger_static_hw_probe()
        self._trigger_pdh_probe()
        self._trigger_gpu_probe()
        self._trigger_extra_temp_probe()
        self._trigger_procs_probe("memory")

    def close(self) -> None:
        with self._pdh_lock:
            if self._pdh_query is not None and win32pdh is not None:
                try:
                    win32pdh.CloseQuery(self._pdh_query)
                except Exception:
                    pass
                self._pdh_query = None

    def __del__(self) -> None:
        self.close()

    def _add_english_counter(self, query, path: str):
        if hasattr(win32pdh, "AddEnglishCounter"):
            return win32pdh.AddEnglishCounter(query, path)
        return win32pdh.AddCounter(query, path)

    def _init_pdh_universal(self) -> None:
        if win32pdh is None:
            return
        try:
            query = win32pdh.OpenQuery()
            has_any = False

            # 1. Universal Thermal Zone Information
            try:
                self._pdh_tz_counter = self._add_english_counter(
                    query, r"\Thermal Zone Information(*)\High Precision Temperature"
                )
                self._pdh_tz_high_prec = True
                has_any = True
            except Exception:
                try:
                    self._pdh_tz_counter = self._add_english_counter(
                        query, r"\Thermal Zone Information(*)\Temperature"
                    )
                    self._pdh_tz_high_prec = False
                    has_any = True
                except Exception:
                    self._pdh_tz_counter = None

            # 2. Universal WDDM GPU Engine Utilization (Intel / AMD / NVIDIA)
            try:
                self._pdh_gpu_util_counter = self._add_english_counter(
                    query, r"\GPU Engine(*)\Utilization Percentage"
                )
                has_any = True
            except Exception:
                self._pdh_gpu_util_counter = None

            # 3. Universal WDDM GPU Adapter Memory (Dedicated & Shared)
            try:
                self._pdh_gpu_vram_ded_counter = self._add_english_counter(
                    query, r"\GPU Adapter Memory(*)\Dedicated Usage"
                )
                has_any = True
            except Exception:
                self._pdh_gpu_vram_ded_counter = None

            try:
                self._pdh_gpu_vram_shr_counter = self._add_english_counter(
                    query, r"\GPU Adapter Memory(*)\Shared Usage"
                )
                has_any = True
            except Exception:
                self._pdh_gpu_vram_shr_counter = None

            if has_any:
                win32pdh.CollectQueryData(query)
                self._pdh_query = query
            else:
                win32pdh.CloseQuery(query)
        except Exception:
            self._pdh_query = None

    def _trigger_pdh_probe(self) -> None:
        if not self._pdh_query or win32pdh is None:
            return
        now = time.monotonic()
        with self._pdh_lock:
            if self._pdh_probing or (now - self._pdh_last_at) < 0.85:
                return
            self._pdh_probing = True
            self._pdh_last_at = now

        def worker() -> None:
            tz_sensors, pdh_gpu = self._read_pdh_telemetry_sync()
            with self._pdh_lock:
                self._pdh_tz_cache = tz_sensors
                self._pdh_gpu_cache = pdh_gpu
                self._pdh_probing = False

        threading.Thread(target=worker, daemon=True).start()

    def _read_pdh_telemetry(self) -> tuple[list[dict[str, Any]], dict[str, Any]]:
        self._trigger_pdh_probe()
        with self._pdh_lock:
            return list(self._pdh_tz_cache), dict(self._pdh_gpu_cache)

    def _read_pdh_telemetry_sync(self) -> tuple[list[dict[str, Any]], dict[str, Any]]:
        tz_sensors: list[dict[str, Any]] = []
        pdh_gpu: dict[str, Any] = {
            "available": False,
            "utilization": None,
            "dedicated_mb": 0,
            "shared_mb": 0,
        }
        with self._pdh_lock:
            query = self._pdh_query
        if not query or win32pdh is None:
            return tz_sensors, pdh_gpu
        try:
            win32pdh.CollectQueryData(query)
        except Exception:
            return tz_sensors, pdh_gpu

        # Thermal zones
        if self._pdh_tz_counter is not None:
            try:
                vals = win32pdh.GetFormattedCounterArray(self._pdh_tz_counter, win32pdh.PDH_FMT_DOUBLE)
                items = list(vals.items())
                for idx, (inst, raw) in enumerate(items):
                    kelvin = raw / 10.0 if self._pdh_tz_high_prec else raw
                    temp_c = round(kelvin - 273.15, 1)
                    if 1.0 <= temp_c <= 125.0:
                        label = f"主板 / 系统温区 {idx + 1}" if len(items) > 1 else "主板 / ACPI 温区"
                        tz_sensors.append(
                            {
                                "id": f"tz_{idx}",
                                "name": label,
                                "source": inst,
                                "temp_c": temp_c,
                                "level": temperature_level(temp_c),
                            }
                        )
            except Exception:
                pass

        # Universal GPU utilization
        if self._pdh_gpu_util_counter is not None:
            try:
                vals = win32pdh.GetFormattedCounterArray(self._pdh_gpu_util_counter, win32pdh.PDH_FMT_DOUBLE)
                if vals:
                    # Group by engine type (engtype_3D, engtype_Copy, etc.) and take peak engine load
                    by_engine: dict[str, float] = {}
                    for inst, pct in vals.items():
                        eng = inst.split("engtype_")[-1] if "engtype_" in inst else "total"
                        by_engine[eng] = by_engine.get(eng, 0.0) + max(0.0, float(pct))
                    peak = max(by_engine.values()) if by_engine else 0.0
                    pdh_gpu["utilization"] = round(min(100.0, max(0.0, peak)), 1)
                    pdh_gpu["available"] = True
            except Exception:
                pass

        # Universal GPU memory
        if self._pdh_gpu_vram_ded_counter is not None:
            try:
                vals = win32pdh.GetFormattedCounterArray(self._pdh_gpu_vram_ded_counter, win32pdh.PDH_FMT_DOUBLE)
                if vals:
                    pdh_gpu["dedicated_mb"] = int(round(sum(max(0.0, float(v)) for v in vals.values()) / (1024 * 1024)))
                    pdh_gpu["available"] = True
            except Exception:
                pass

        if self._pdh_gpu_vram_shr_counter is not None:
            try:
                vals = win32pdh.GetFormattedCounterArray(self._pdh_gpu_vram_shr_counter, win32pdh.PDH_FMT_DOUBLE)
                if vals:
                    pdh_gpu["shared_mb"] = int(round(sum(max(0.0, float(v)) for v in vals.values()) / (1024 * 1024)))
            except Exception:
                pass

        return tz_sensors, pdh_gpu

    def _trigger_static_hw_probe(self) -> None:
        ps_script = (
            "$mods = @(Get-CimInstance Win32_PhysicalMemory -ErrorAction SilentlyContinue | "
            "Select-Object BankLabel,DeviceLocator,Capacity,ConfiguredClockSpeed,Speed,SMBIOSMemoryType,MemoryType,Manufacturer,PartNumber); "
            "$slots = (Get-CimInstance Win32_PhysicalMemoryArray -ErrorAction SilentlyContinue | "
            "Measure-Object -Property MemoryDevices -Sum).Sum; "
            "$gpus = @(Get-CimInstance Win32_VideoController -ErrorAction SilentlyContinue | "
            "Select-Object Name,AdapterRAM); "
            "@{ram=@{total_slots=$slots; modules=$mods}; gpus=$gpus} | ConvertTo-Json -Depth 5 -Compress"
        )

        def worker() -> None:
            if platform.system() != "Windows":
                return
            try:
                out = subprocess.check_output(
                    ["powershell", "-NoProfile", "-Command", ps_script],
                    stderr=subprocess.DEVNULL,
                    timeout=7.0,
                    creationflags=CREATE_NO_WINDOW,
                )
                raw = out.decode("utf-8", errors="ignore").strip()
                if not raw:
                    return
                parsed = json.loads(raw)
                ram_parsed = parse_ram_hardware_json(json.dumps(parsed.get("ram") or {}))
                gpu_parsed = parse_gpu_controllers_json(json.dumps(parsed.get("gpus") or []))
                with self._hw_lock:
                    self._ram_hw = ram_parsed
                    if gpu_parsed["primary_name"]:
                        self._gpu_hw = gpu_parsed
            except Exception:
                pass

        threading.Thread(target=worker, daemon=True).start()

    def _trigger_gpu_probe(self) -> None:
        if not self._nvidia_smi:
            return
        with self._gpu_lock:
            if self._gpu_probing:
                return
            self._gpu_probing = True

        def worker() -> None:
            parsed = None
            try:
                out = subprocess.check_output(
                    [
                        self._nvidia_smi,
                        "--query-gpu=name,utilization.gpu,memory.used,memory.total,temperature.gpu",
                        "--format=csv,noheader,nounits",
                    ],
                    stderr=subprocess.DEVNULL,
                    timeout=3.0,
                    creationflags=CREATE_NO_WINDOW,
                )
                parsed = parse_nvidia_smi_output(out.decode("utf-8", errors="ignore"))
            except Exception:
                parsed = None
            with self._gpu_lock:
                if parsed:
                    self._nvidia_cache = parsed
                self._gpu_probing = False

        threading.Thread(target=worker, daemon=True).start()

    def _trigger_extra_temp_probe(self) -> None:
        """Probe optional LibreHardwareMonitor/OpenHardwareMonitor & elevated Storage sensors (throttled to 4s)."""
        now = time.monotonic()
        with self._extra_temp_lock:
            if self._extra_temp_probing or (now - self._last_extra_temp_at) < 4.0:
                return
            self._extra_temp_probing = True
            self._last_extra_temp_at = now

        ps_script = (
            "$res = @(); "
            "foreach ($ns in @('root/LibreHardwareMonitor','root/OpenHardwareMonitor')) { "
            "  $s = Get-CimInstance -Namespace $ns -ClassName Sensor -Filter \"SensorType='Temperature'\" -ErrorAction SilentlyContinue; "
            "  if ($s) { foreach ($x in $s) { if ($x.Value -gt 0 -and $x.Value -lt 125) { $res += @{name=$x.Name; source=$ns.Split('/')[1]; temp_c=[math]::Round([double]$x.Value,1)} } }; break } "
            "}; "
            "$disks = Get-PhysicalDisk -ErrorAction SilentlyContinue; "
            "if ($disks) { foreach ($d in $disks) { "
            "  $rc = $d | Get-StorageReliabilityCounter -ErrorAction SilentlyContinue; "
            "  if ($rc -and $rc.Temperature -gt 0 -and $rc.Temperature -lt 125) { $res += @{name=('硬盘 ' + $d.FriendlyName); source='SMART'; temp_c=[double]$rc.Temperature} } "
            "} }; "
            "if ($res.Count -gt 0) { $res | ConvertTo-Json -Depth 3 -Compress }"
        )

        def worker() -> None:
            if platform.system() != "Windows":
                parsed_linux: list[dict[str, Any]] = []
                try:
                    temps = getattr(psutil, "sensors_temperatures", lambda: {})() or {}
                    for chip, entries in temps.items():
                        for entry in entries:
                            if entry.current and 0 < entry.current < 125:
                                label = clean_hw_text(entry.label) or chip
                                parsed_linux.append({
                                    "name": label,
                                    "source": chip,
                                    "temp_c": round(float(entry.current), 1),
                                    "level": temperature_level(float(entry.current)),
                                })
                except Exception:
                    pass
                with self._extra_temp_lock:
                    self._extra_temps = parsed_linux[:8]
                    self._extra_temp_probing = False
                return
            parsed: list[dict[str, Any]] = []
            try:
                out = subprocess.check_output(
                    ["powershell", "-NoProfile", "-Command", ps_script],
                    stderr=subprocess.DEVNULL,
                    timeout=3.5,
                    creationflags=CREATE_NO_WINDOW,
                )
                parsed = parse_extra_sensors_json(out.decode("utf-8", errors="ignore"))
            except Exception:
                parsed = []
            with self._extra_temp_lock:
                self._extra_temps = parsed[:8]
                self._extra_temp_probing = False

        threading.Thread(target=worker, daemon=True).start()

    def _trigger_procs_probe(self, sort_by: str = "memory") -> None:
        now = time.monotonic()
        with self._proc_lock:
            if self._procs_probing:
                return
            if self._cached_procs and sort_by == self._last_procs_sort and (now - self._last_procs_at) < 2.0:
                return
            self._procs_probing = True

        def worker() -> None:
            try:
                rows = self._collect_top_processes(sort_by=sort_by, limit=8)
                with self._proc_lock:
                    self._cached_procs = rows
                    self._last_procs_at = time.monotonic()
                    self._last_procs_sort = sort_by
            except Exception:
                pass
            finally:
                with self._proc_lock:
                    self._procs_probing = False

        threading.Thread(target=worker, daemon=True).start()

    def _collect_top_processes(self, sort_by: str = "memory", limit: int = 8) -> list[dict[str, Any]]:
        rows: list[dict[str, Any]] = []
        seen_pids: set[int] = set()
        for proc in psutil.process_iter(["pid", "name", "memory_info"]):
            pid = proc.info.get("pid", 0)
            if pid <= 0:
                continue
            seen_pids.add(pid)
            cached = self._proc_cache.get(pid)
            if cached is None:
                cached = proc
                self._proc_cache[pid] = cached
                try:
                    cached.cpu_percent(interval=None)
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    pass
                cpu_val = 0.0
            else:
                try:
                    cpu_val = cached.cpu_percent(interval=None) / self._logical_cores
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    cpu_val = 0.0

            mem_info = proc.info.get("memory_info")
            mem_bytes = mem_info.rss if mem_info else 0
            name = (proc.info.get("name") or f"PID {pid}").strip()
            rows.append(
                {
                    "pid": pid,
                    "name": name,
                    "cpu_percent": round(max(0.0, min(100.0, cpu_val)), 1),
                    "memory_bytes": mem_bytes,
                    "memory_text": format_bytes(mem_bytes),
                }
            )

        for stale in list(self._proc_cache.keys()):
            if stale not in seen_pids:
                self._proc_cache.pop(stale, None)

        if sort_by == "cpu":
            rows.sort(key=lambda r: (r["cpu_percent"], r["memory_bytes"]), reverse=True)
        else:
            rows.sort(key=lambda r: (r["memory_bytes"], r["cpu_percent"]), reverse=True)
        return rows[:limit]

    def _collect_disks(self) -> list[dict[str, Any]]:
        disks: list[dict[str, Any]] = []
        seen_mounts: set[str] = set()
        for part in psutil.disk_partitions(all=False):
            if not part.mountpoint or part.mountpoint in seen_mounts:
                continue
            if "cdrom" in part.opts.lower() or not part.fstype:
                continue
            try:
                usage = psutil.disk_usage(part.mountpoint)
            except (PermissionError, OSError):
                continue
            seen_mounts.add(part.mountpoint)
            disks.append(
                {
                    "mount": part.mountpoint.rstrip("\\") or part.mountpoint,
                    "fstype": part.fstype,
                    "percent": round(usage.percent, 1),
                    "used_text": format_bytes(usage.used),
                    "total_text": format_bytes(usage.total),
                    "free_text": format_bytes(usage.free),
                }
            )
        return disks

    def _build_gpu_payload(self, pdh_gpu: dict[str, Any], gpu_hw: dict[str, Any]) -> dict[str, Any]:
        with self._gpu_lock:
            nv = dict(self._nvidia_cache) if self._nvidia_cache else None

        if nv and nv.get("available"):
            return nv

        primary_name = gpu_hw.get("primary_name") or self._reg_gpu_name or "集成 / 通用显卡"
        total_mb = int(gpu_hw.get("total_vram_mb") or 0)
        ded_mb = int(pdh_gpu.get("dedicated_mb") or 0)
        shr_mb = int(pdh_gpu.get("shared_mb") or 0)
        used_mb = ded_mb if ded_mb > 0 else shr_mb
        mem_pct = round((used_mb / total_mb * 100.0), 1) if total_mb > 0 and used_mb > 0 else 0.0
        util = pdh_gpu.get("utilization")

        return {
            "available": bool(pdh_gpu.get("available")),
            "source": "windows-pdh",
            "name": primary_name,
            "utilization": util if util is not None else 0.0,
            "memory_used_mb": used_mb,
            "memory_total_mb": total_mb,
            "memory_shared_mb": shr_mb,
            "memory_percent": mem_pct,
            "temperature_c": None,
        }

    def snapshot(self, sort_by: str = "memory") -> dict[str, Any]:
        with self._lock:
            now = time.monotonic()
            dt = max(0.2, now - self._last_time)

            if self._last_cpu_at == 0.0 or (now - self._last_cpu_at) >= 0.35:
                cpu_total = round(psutil.cpu_percent(interval=None), 1)
                cpu_per_core = [round(v, 1) for v in psutil.cpu_percent(interval=None, percpu=True)]
                if cpu_total == 0.0 and cpu_per_core and any(v > 0.0 for v in cpu_per_core):
                    cpu_total = round(sum(cpu_per_core) / len(cpu_per_core), 1)
                if cpu_total > 0.0 or self._last_cpu_total == 0.0:
                    self._last_cpu_total = cpu_total
                    self._last_cpu_per_core = cpu_per_core
                else:
                    cpu_total = self._last_cpu_total
                    cpu_per_core = list(self._last_cpu_per_core)
                if cpu_total > 0.0:
                    self._last_cpu_at = now
            else:
                cpu_total = self._last_cpu_total
                cpu_per_core = list(self._last_cpu_per_core)
            freq = psutil.cpu_freq()
            freq_ghz = round(freq.current / 1000.0, 2) if freq and freq.current else None

            vm = psutil.virtual_memory()
            swap = psutil.swap_memory()

            disk_now = psutil.disk_io_counters()
            read_rate = 0.0
            write_rate = 0.0
            if disk_now and self._last_disk:
                read_rate = max(0.0, (disk_now.read_bytes - self._last_disk.read_bytes) / dt)
                write_rate = max(0.0, (disk_now.write_bytes - self._last_disk.write_bytes) / dt)
            self._last_disk = disk_now

            net_now = psutil.net_io_counters()
            recv_rate = 0.0
            sent_rate = 0.0
            if net_now and self._last_net:
                recv_rate = max(0.0, (net_now.bytes_recv - self._last_net.bytes_recv) / dt)
                sent_rate = max(0.0, (net_now.bytes_sent - self._last_net.bytes_sent) / dt)
            self._last_net = net_now
            self._last_time = now

            tz_sensors, pdh_gpu = self._read_pdh_telemetry()

            self._trigger_gpu_probe()
            self._trigger_extra_temp_probe()

            with self._hw_lock:
                ram_hw = dict(self._ram_hw)
                gpu_hw = dict(self._gpu_hw)

            gpu = self._build_gpu_payload(pdh_gpu, gpu_hw)

            # Aggregate all temperature sensors across layers (deduplicated)
            temp_sensors: list[dict[str, Any]] = []
            if gpu.get("available") and gpu.get("temperature_c") is not None:
                g_temp = float(gpu["temperature_c"])
                temp_sensors.append(
                    {
                        "id": "gpu_core",
                        "name": "显卡核心 (GPU)",
                        "source": gpu.get("name") or "GPU",
                        "temp_c": round(g_temp, 1),
                        "level": temperature_level(g_temp),
                    }
                )
            temp_sensors.extend(tz_sensors)
            with self._extra_temp_lock:
                extra = list(self._extra_temps)
            seen_names = {s["name"] for s in temp_sensors}
            for s in extra:
                if s["name"] not in seen_names:
                    temp_sensors.append(s)
                    seen_names.add(s["name"])

            max_temp_c = max((s["temp_c"] for s in temp_sensors), default=None)
            primary_temp = temp_sensors[0] if temp_sensors else None

            batt_raw = psutil.sensors_battery()
            battery = None
            if batt_raw is not None:
                battery = {
                    "percent": round(batt_raw.percent, 1),
                    "plugged": bool(batt_raw.power_plugged),
                }

            uptime_str = format_uptime(time.time() - self._boot_time)
            if not self._cached_disks or (now - self._last_disks_at) >= 5.0:
                self._cached_disks = self._collect_disks()
                self._last_disks_at = now
            disks = self._cached_disks

            self._trigger_procs_probe(sort_by)
            with self._proc_lock:
                procs = list(self._cached_procs)

            ram_spec_parts = []
            if ram_hw.get("memory_type"):
                ram_spec_parts.append(ram_hw["memory_type"])
            if ram_hw.get("speed_mhz"):
                ram_spec_parts.append(f"{ram_hw['speed_mhz']} MHz")
            if ram_hw.get("used_slots"):
                if ram_hw.get("total_slots"):
                    ram_spec_parts.append(f"已插 {ram_hw['used_slots']}/{ram_hw['total_slots']} 槽")
                else:
                    ram_spec_parts.append(f"{ram_hw['used_slots']} 条")
            ram_spec_text = " · ".join(ram_spec_parts)

            temp_summary = (
                " / ".join(f"{s['name']} {s['temp_c']:.1f}°C" for s in temp_sensors)
                if temp_sensors
                else "未检测到系统开放的温度传感器"
            )

            gpu_vram_desc = (
                f"显存 {gpu['memory_used_mb']}/{gpu['memory_total_mb']} MB"
                if gpu.get("memory_total_mb", 0) > 0
                else (f"已用显存 {gpu['memory_used_mb']} MB" if gpu.get("memory_used_mb", 0) > 0 else "")
            )
            gpu_summary = gpu["name"]
            if gpu.get("available"):
                details = [f"负载 {gpu['utilization']:.0f}%"]
                if gpu_vram_desc:
                    details.append(gpu_vram_desc)
                if gpu.get("temperature_c") is not None:
                    details.append(f"{gpu['temperature_c']}°C")
                gpu_summary += f"（{' · '.join(details)}）"

            summary_lines = [
                f"主机：{self._hostname}（{self._os_name}）",
                f"处理器：{self._cpu_name}（{self._physical_cores} 核 {self._logical_cores} 线程）",
                f"CPU 负载：{cpu_total:.1f}%" + (f" · {freq_ghz:.2f} GHz" if freq_ghz else ""),
                f"内存：{format_bytes(vm.used)} / {format_bytes(vm.total)}（{vm.percent:.1f}%）"
                + (f" · {ram_spec_text}" if ram_spec_text else ""),
                f"显卡：{gpu_summary}",
                f"温度：{temp_summary}",
                f"开机运行：{uptime_str}",
            ]

            return {
                "ok": True,
                "cpu": {
                    "percent": cpu_total,
                    "per_core": cpu_per_core,
                    "physical_cores": self._physical_cores,
                    "logical_cores": self._logical_cores,
                    "freq_ghz": freq_ghz,
                    "name": self._cpu_name,
                },
                "memory": {
                    "percent": round(vm.percent, 1),
                    "used_text": format_bytes(vm.used),
                    "total_text": format_bytes(vm.total),
                    "available_text": format_bytes(vm.available),
                    "free_text": format_bytes(vm.free),
                    "swap_used_text": format_bytes(swap.used),
                    "swap_total_text": format_bytes(swap.total),
                    "swap_percent": round(swap.percent, 1),
                    "spec_text": ram_spec_text,
                    "hardware": ram_hw,
                },
                "gpu": gpu,
                "temperatures": {
                    "available": len(temp_sensors) > 0,
                    "max_c": max_temp_c,
                    "level": temperature_level(max_temp_c),
                    "primary_name": primary_temp["name"] if primary_temp else "",
                    "sensors": temp_sensors,
                },
                "io": {
                    "disk_read_text": format_rate(read_rate),
                    "disk_write_text": format_rate(write_rate),
                    "net_recv_text": format_rate(recv_rate),
                    "net_sent_text": format_rate(sent_rate),
                },
                "disks": disks,
                "processes": procs,
                "system": {
                    "hostname": self._hostname,
                    "os": self._os_name,
                    "uptime": uptime_str,
                    "battery": battery,
                },
                "summary_text": "\n".join(summary_lines),
            }
