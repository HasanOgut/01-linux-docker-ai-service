import json
import os
import shutil
import socket
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


class SystemMonitor:
    """Linux /proc sanal dosya sisteminden donanım ve süreç metriklerini toplar."""

    def __init__(self, report_dir: str = "system_monitor/reports") -> None:
        self.report_dir = Path(report_dir)
        self.report_dir.mkdir(parents=True, exist_ok=True)

    @staticmethod
    def _read_cpu_times() -> tuple[int, int]:
        """/proc/stat ilk satırından (idle_time, total_time) jiffy değerlerini döner."""
        with open("/proc/stat", "r", encoding="utf-8") as f:
            first_line = f.readline().strip()

        parts = first_line.split()
        values = [int(x) for x in parts[1:]]
        idle_time = values[3] + values[4]  # idle + iowait
        total_time = sum(values)
        return idle_time, total_time

    def get_cpu_metrics(self, interval: float = 0.5) -> dict[str, Any]:
        """Belirtilen saniye aralığında CPU kullanım yüzdesini ve yük ortalamasını hesaplar."""
        idle_1, total_1 = self._read_cpu_times()
        time.sleep(interval)
        idle_2, total_2 = self._read_cpu_times()

        delta_idle = idle_2 - idle_1
        delta_total = total_2 - total_1

        cpu_percent = 0.0
        if delta_total > 0:
            cpu_percent = round((1.0 - (delta_idle / delta_total)) * 100.0, 2)

        load_1m, load_5m, load_15m = os.getloadavg()

        return {
            "logical_cores": os.cpu_count(),
            "usage_percent": cpu_percent,
            "load_average": {
                "1m": round(load_1m, 2),
                "5m": round(load_5m, 2),
                "15m": round(load_15m, 2),
            },
        }

    def get_memory_metrics(self) -> dict[str, Any]:
        """/proc/meminfo üzerinden RAM kullanımını MB cinsinden hesaplar."""
        meminfo: dict[str, int] = {}
        with open("/proc/meminfo", "r", encoding="utf-8") as f:
            for line in f:
                if ":" not in line:
                    continue
                key, val = line.split(":", 1)
                meminfo[key.strip()] = int(val.strip().split()[0])

        total_mb = round(meminfo.get("MemTotal", 0) / 1024, 2)
        available_mb = round(meminfo.get("MemAvailable", 0) / 1024, 2)
        used_mb = round(total_mb - available_mb, 2)
        used_percent = round((used_mb / total_mb) * 100.0, 2) if total_mb > 0 else 0.0

        return {
            "total_mb": total_mb,
            "used_mb": used_mb,
            "available_mb": available_mb,
            "used_percent": used_percent,
        }

    def get_disk_metrics(self, path: str = "/") -> dict[str, Any]:
        """Hedef dizinin bağlı olduğu dosya sisteminin doluluk bilgisini GB cinsinden döner."""
        usage = shutil.disk_usage(path)
        gb_div = 1024 ** 3
        total_gb = round(usage.total / gb_div, 2)
        used_gb = round(usage.used / gb_div, 2)
        free_gb = round(usage.free / gb_div, 2)
        used_percent = round((usage.used / usage.total) * 100.0, 2) if usage.total > 0 else 0.0

        return {
            "mount_point": path,
            "total_gb": total_gb,
            "used_gb": used_gb,
            "free_gb": free_gb,
            "used_percent": used_percent,
        }

    def get_top_processes(self, limit: int = 5) -> list[dict[str, Any]]:
        """En çok fiziksel RAM (VmRSS) tüketen süreçleri sıralar."""
        processes: list[dict[str, Any]] = []
        proc_path = Path("/proc")

        for entry in proc_path.iterdir():
            if not entry.name.isdigit():
                continue

            pid = int(entry.name)
            try:
                name = (entry / "comm").read_text(encoding="utf-8").strip()
                rss_kb = 0
                with open(entry / "status", "r", encoding="utf-8") as status_file:
                    for line in status_file:
                        if line.startswith("VmRSS:"):
                            rss_kb = int(line.split()[1])
                            break

                processes.append({
                    "pid": pid,
                    "name": name,
                    "rss_mb": round(rss_kb / 1024, 2),
                })
            except (FileNotFoundError, PermissionError, ProcessLookupError):
                continue

        processes.sort(key=lambda p: p["rss_mb"], reverse=True)
        return processes[:limit]

    def get_network_metrics(self) -> list[dict[str, Any]]:
        """/proc/net/dev dosyasından ağ arayüzlerinin RX/TX bayt sayaçlarını okur."""
        interfaces: list[dict[str, Any]] = []
        with open("/proc/net/dev", "r", encoding="utf-8") as f:
            lines = f.readlines()[2:]

        for line in lines:
            if ":" not in line:
                continue
            iface_name, stats_str = line.split(":", 1)
            stats = stats_str.split()
            interfaces.append({
                "interface": iface_name.strip(),
                "rx_mb": round(int(stats[0]) / (1024 ** 2), 2),
                "tx_mb": round(int(stats[8]) / (1024 ** 2), 2),
            })

        return interfaces

    def collect_all(self) -> dict[str, Any]:
        """Tüm sistem metriklerini tek bir yapılandırılmış sözlükte toplar."""
        return {
            "timestamp_utc": datetime.now(timezone.utc).isoformat(),
            "hostname": socket.gethostname(),
            "architecture": os.uname().machine,
            "cpu": self.get_cpu_metrics(),
            "memory": self.get_memory_metrics(),
            "disk": self.get_disk_metrics("/"),
            "top_processes_by_ram": self.get_top_processes(limit=5),
            "network_interfaces": self.get_network_metrics(),
        }

    def save_report(self) -> Path:
        """Toplanan verileri zaman damgalı JSON dosyası olarak kaydeder."""
        data = self.collect_all()
        file_stamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
        output_path = self.report_dir / f"system_report_{file_stamp}.json"

        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

        return output_path


if __name__ == "__main__":
    monitor = SystemMonitor()
    saved_file = monitor.save_report()
    print(f"Rapor kaydedildi: {saved_file}")
    print(saved_file.read_text(encoding="utf-8"))
