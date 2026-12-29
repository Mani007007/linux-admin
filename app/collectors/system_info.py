import psutil
import platform
import time


def get_system_info():
    boot_time = psutil.boot_time()
    uptime_seconds = time.time() - boot_time
    return {
        "system": platform.system(),
        "hostname": platform.node(),
        "architecture": platform.machine(),
        "processor": platform.processor(),
        "cpu": {
            "physical_cores": psutil.cpu_count(logical=False),
            "logical_cores": psutil.cpu_count(logical=True),
            "usage_percent": psutil.cpu_percent(interval=1),
        },
        "memory": {
            "total_gb": round(psutil.virtual_memory().total / (1024**3), 2),
            "used_gb": round(psutil.virtual_memory().used / (1024**3), 2),
            "available_gb": round(psutil.virtual_memory().available / (1024**3), 2),
            "usage_percent": psutil.virtual_memory().percent,
        },
        "swap": {
            "total_gb": round(psutil.swap_memory().total / (1024**3), 2),
            "used_gb": round(psutil.swap_memory().used / (1024**3), 2),
            "usage_percent": psutil.swap_memory().percent,
        },
        "uptime_hours": round(uptime_seconds / 3600, 2),
    }
