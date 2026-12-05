from __future__ import annotations
 
import os
import platform
import socket
import subprocess
import time
import psutil
W = 50

_OS_NAMES ={"Windows": "Windows", "Linux": "Linux", "Darwin": "macOS"}

def gb(n:float)->float:
    return n/(1024**3)

def lan_ip()->str:
    """"The address other computers on the same WiFi use to reach this machine."""
    probe = socket.socket(socket.AF_INET,socket.SOCK_DGRAM)

    try:
        probe.connect(("10.254.254.254",1))
        return probe.getsockname()[0]
    except OSError:
        return "127.0.0.1"
    finally:
        probe.close()

def _run(cmd: list[str],timeout:float =5)->str | None:
    """Run a command; return its stdout, or None if it is missing, hangs, or fails."""
    try:
        result = subprocess.run(cmd,capture_output = True,text = True,timeout = timeout)
    except(FileNotFoundError,subprocess.TimeoutExpired):
        return None
    return result.stdout.strip() if result.returncode ==0 else None


class HealthChecker:
    DOCKER_CACHE_SECONDS= 30

    def __inti__(self)->None:
        self._started = time.monotonic()
        self._docker_cache: tuple[float,dict]|None = None
        psutil.cpu_percent(interval=None)

        def os_name(self)->str:
            return _OS_NAMES.get(platform.system(),platform.system())

        def cpu(self,sample:float | None= None)->dict:
            """Usage is measured since the previous call, unless `sample` seconds is given"""
            freq = psutil.cpu_freq()
            threads = psutil.cpu_count(logical=True)
            return {
                "cores": psutil.cpu_count(logical=False) or threads,
                "threads": threads,
                "freq_mhz": round(freq.current) if freq else None,
                "percent": psutil.cpu_percent(interval=sample),
            }

    def ram(self) -> dict:
        mem = psutil.virtual_memory()
        return {
            "total_gb": round(gb(mem.total), 1),
            "used_gb": round(gb(mem.used), 1),
            "percent": mem.percent,
        }

    def disk(self) -> dict:
        usage = psutil.disk_usage(os.path.abspath(os.sep))  # C:\ on Windows, / elsewhere
        return {
            "total_gb": round(gb(usage.total), 1),
            "used_gb": round(gb(usage.used), 1),
            "percent": usage.percent,
        }

    def docker(self) -> dict:
        """Is Docker installed, and is its engine actually running? Cached for 30 s."""
        now = time.monotonic()
        if self._docker_cache and now - self._docker_cache[0] < self.DOCKER_CACHE_SECONDS:
            return self._docker_cache[1]

        client = _run(["docker", "--version"])
        if client is None:
            info = {"installed": False, "running": False, "client": None, "engine": None}
        else:
            engine = _run(["docker", "info", "--format", "{{.ServerVersion}}"])
            info = {
                "installed": True,
                "running": engine is not None,
                "client": client,
                "engine": engine or None,
            }
        self._docker_cache = (now, info)
        return info

    def machine_uptime(self) -> int:
        """Seconds since the computer booted."""
        return int(time.time() - psutil.boot_time())

    def server_uptime(self) -> int:
        """Seconds since this server process started."""
        return int(time.monotonic() - self._started)

    # ---------- combined views ----------

    def snapshot(self) -> dict:
        """Everything the status command returns, as a JSON-friendly dict."""
        return {
            "host": platform.node(),
            "os": f"{self.os_name()} {platform.release()}",
            "cpu": self.cpu(),
            "ram": self.ram(),
            "disk": self.disk(),
            "docker": self.docker(),
            "uptime": self.machine_uptime(),
            "server_uptime": self.server_uptime(),
        }

    def startup_report(self, port: int) -> str:
        """The boxed banner printed once when the server boots."""
        
        sep = "─" * W
        cpu, ram, disk, dock = self.cpu(sample=0.5), self.ram(), self.disk(), self.docker()
        freq = f"{cpu['freq_mhz']} MHz" if cpu["freq_mhz"] else "N/A"
        if not dock["installed"]:
            docker_line = "not installed"
        elif dock["running"]:
            docker_line = f"engine {dock['engine']} running"
        else:
            docker_line = "installed, but engine NOT running"

        return "\n".join(
            [
                sep,
                f"{'WHALEWS SERVER':^{W}}",
                sep,
                f"  Host         : {platform.node()}",
                f"  OS           : {self.os_name()} {platform.release()}",
                f"  CPU          : {cpu['cores']} cores / {cpu['threads']} threads",
                f"  Frequency    : {freq}",
                f"  Usage        : {cpu['percent']:.1f}%",
                f"  RAM          : {ram['total_gb']} GB total",
                f"                 {ram['used_gb']} GB used  ({ram['percent']}%)",
                f"  Disk         : {disk['total_gb']} GB total",
                f"                 {disk['used_gb']} GB used  ({disk['percent']}%)",
                f"  Docker       : {docker_line}",
                f"  Uptime       : {self.machine_uptime() / 3600:.1f} h",
                sep,
                f"  Connect      : ws://{lan_ip()}:{port}",
                sep,
            ]
        )


if __name__ == "__main__":
    print(HealthChecker().startup_report(8765))