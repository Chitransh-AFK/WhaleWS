import os 
import psutil
import subprocess
import platform
import time

def getOS():
    kernel = os.name
    if kernel=='nt':
        return "WINDOWS"
    elif kernel=='posix':
        return "LINUX"
    else:
        return "MAC"

def dockVer():
    
    dockver= subprocess.run(["docker","--version"],capture_output=True,text=True)
    print(dockver.stdout.strip())
def gb(n):
    return n / (1024 ** 3)
def serverSpec():
    W = 50
    sep = "─" * W

    print(sep)
    print(f"{'SYSTEM INFORMATION':^{W}}")
    print(sep)

    # CPU
    freq = psutil.cpu_freq()
    freq_str = f"{freq.current:.0f} MHz" if freq else "N/A"
    print(f"  CPU          : {psutil.cpu_count(logical=False)} cores / {psutil.cpu_count(logical=True)} threads")
    print(f"  Frequency    : {freq_str}")
    print(f"  Usage        : {psutil.cpu_percent(interval=1):.1f}%")

    # RAM
    mem = psutil.virtual_memory()
    print(f"  RAM          : {gb(mem.total):.1f} GB total")
    print(f"                 {gb(mem.used):.1f} GB used  ({mem.percent}%)")

    # Disk
    disk = psutil.disk_usage('C:\\' if platform.system() == 'Windows' else '/')
    print(f"  Disk         : {gb(disk.total):.1f} GB total")
    print(f"                 {gb(disk.used):.1f} GB used  ({disk.percent}%)")

    # System
    up = (time.time() - psutil.boot_time()) / 3600
    print(f"  OS           : {platform.system()} {platform.release()}")
    print(f"  Uptime       : {up:.1f} h")

    print(sep)


def health_check():
    serverOS= getOS()
    print ("...Checking the Server Health...") 
    print("Server OS:",serverOS)
    dockVer()
    serverSpec()
