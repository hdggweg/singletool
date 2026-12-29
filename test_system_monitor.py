import unittest

from system_monitor import (
    SystemMonitor,
    clean_hw_text,
    format_bytes,
    format_rate,
    format_uptime,
    parse_extra_sensors_json,
    parse_gpu_controllers_json,
    parse_nvidia_smi_output,
    parse_ram_hardware_json,
    temperature_level,
)


class SystemMonitorTests(unittest.TestCase):
    def test_format_bytes(self):
        self.assertEqual(format_bytes(512), "512 B")
        self.assertEqual(format_bytes(1024), "1.00 KB")
        self.assertEqual(format_bytes(15 * 1024 * 1024), "15.0 MB")
        self.assertEqual(format_bytes(16 * 1024 ** 3), "16.0 GB")

    def test_format_rate(self):
        self.assertEqual(format_rate(0), "0 B/s")
        self.assertEqual(format_rate(2048), "2.0 KB/s")
        self.assertEqual(format_rate(3.5 * 1024 * 1024), "3.50 MB/s")

    def test_format_uptime(self):
        self.assertEqual(format_uptime(45), "0 分 45 秒")
        self.assertEqual(format_uptime(3725), "1 小时 2 分")
        self.assertEqual(format_uptime(90000), "1 天 1 小时 0 分")

    def test_parse_nvidia_smi_output(self):
        raw = "NVIDIA GeForce RTX 4060, 27, 2048, 8192, 52\n"
        parsed = parse_nvidia_smi_output(raw)
        self.assertIsNotNone(parsed)
        self.assertTrue(parsed["available"])
        self.assertEqual(parsed["name"], "NVIDIA GeForce RTX 4060")
        self.assertEqual(parsed["utilization"], 27.0)
        self.assertEqual(parsed["memory_used_mb"], 2048)
        self.assertEqual(parsed["memory_total_mb"], 8192)
        self.assertEqual(parsed["memory_percent"], 25.0)
        self.assertEqual(parsed["temperature_c"], 52)

    def test_parse_nvidia_smi_invalid(self):
        self.assertIsNone(parse_nvidia_smi_output(""))
        self.assertIsNone(parse_nvidia_smi_output("bad line"))

    def test_temperature_level(self):
        self.assertEqual(temperature_level(None), "unknown")
        self.assertEqual(temperature_level(45.0), "cool")
        self.assertEqual(temperature_level(68.5), "warm")
        self.assertEqual(temperature_level(85.0), "hot")

    def test_parse_ram_hardware_json(self):
        raw = (
            '{"total_slots":2,"modules":[{"BankLabel":"BANK 0","DeviceLocator":"DIMM0",'
            '"Capacity":17179869184,"ConfiguredClockSpeed":3200,"Speed":3200,'
            '"SMBIOSMemoryType":26,"Manufacturer":"A-DATA","PartNumber":"AD4U3200"}]}'
        )
        parsed = parse_ram_hardware_json(raw)
        self.assertEqual(parsed["total_slots"], 2)
        self.assertEqual(parsed["used_slots"], 1)
        self.assertEqual(parsed["memory_type"], "DDR4")
        self.assertEqual(parsed["speed_mhz"], 3200)
        self.assertEqual(len(parsed["modules"]), 1)
        self.assertEqual(parsed["modules"][0]["capacity_text"], "16.0 GB")
        self.assertEqual(parsed["modules"][0]["manufacturer"], "A-DATA")

    def test_universal_clean_and_parsers(self):
        self.assertEqual(clean_hw_text("To Be Filled By O.E.M.", "通用"), "通用")
        self.assertEqual(clean_hw_text("0000", "通用"), "通用")
        self.assertEqual(clean_hw_text("  Intel  Iris Xe "), "Intel Iris Xe")

        gpus = parse_gpu_controllers_json(
            '[{"Name":"Microsoft Basic Display Adapter","AdapterRAM":0},'
            '{"Name":"AMD Radeon(TM) Graphics","AdapterRAM":2147483648}]'
        )
        self.assertEqual(gpus["primary_name"], "AMD Radeon(TM) Graphics")
        self.assertEqual(gpus["total_vram_mb"], 2048)

        sensors = parse_extra_sensors_json(
            '[{"name":"CPU Package","source":"LibreHardwareMonitor","temp_c":58.4},'
            '{"name":"Bad","source":"X","temp_c":999}]'
        )
        self.assertEqual(len(sensors), 1)
        self.assertEqual(sensors[0]["name"], "CPU Package")
        self.assertEqual(sensors[0]["level"], "cool")

    def test_universal_gpu_pdh_fallback(self):
        mon = SystemMonitor()
        mon._nvidia_cache = None
        payload = mon._build_gpu_payload(
            {"available": True, "utilization": 34.5, "dedicated_mb": 512, "shared_mb": 128},
            {"primary_name": "Intel(R) Iris(R) Xe Graphics", "total_vram_mb": 2048},
        )
        self.assertTrue(payload["available"])
        self.assertEqual(payload["source"], "windows-pdh")
        self.assertEqual(payload["name"], "Intel(R) Iris(R) Xe Graphics")
        self.assertEqual(payload["utilization"], 34.5)
        self.assertEqual(payload["memory_used_mb"], 512)
        self.assertEqual(payload["memory_total_mb"], 2048)

    def test_snapshot_structure(self):
        mon = SystemMonitor()
        snap = mon.snapshot(sort_by="memory")
        self.assertTrue(snap["ok"])
        self.assertGreaterEqual(snap["cpu"]["percent"], 0.0)
        self.assertGreater(snap["cpu"]["logical_cores"], 0)
        self.assertGreater(len(snap["cpu"]["per_core"]), 0)
        self.assertGreaterEqual(snap["memory"]["percent"], 0.0)
        self.assertIn("hardware", snap["memory"])
        self.assertIn("swap_percent", snap["memory"])
        self.assertIn("temperatures", snap)
        self.assertIsInstance(snap["temperatures"]["sensors"], list)
        self.assertIsInstance(snap["disks"], list)
        self.assertIsInstance(snap["processes"], list)
        self.assertIn("summary_text", snap)
        self.assertIn("处理器：", snap["summary_text"])
        self.assertIn("温度：", snap["summary_text"])

        snap_cpu = mon.snapshot(sort_by="cpu")
        self.assertTrue(snap_cpu["ok"])


if __name__ == "__main__":
    unittest.main()
