import psutil
import time
import psutil
from enum import StrEnum


class ProcessType(StrEnum):
    CPU = "cpu"
    MEMORY = "memory"


class ProcessStatus(StrEnum):
    RUNNING = "running"
    SLEEPING = "sleeping"
    DISK_SLEEP = "disk-sleep"
    STOPPED = "stopped"
    ZOMBIE = "zombie"


class ProcessUtilities:
    def __init__(self, p_type, p_count, p_status):
        if p_count < 1:
            raise ValueError("Process count must be greater than zero")
        self.p_type = ProcessType(p_type.lower())
        self.p_count = p_count
        self.p_status = ProcessStatus(p_status.lower())

    def __str__(self):
        return f"""This is process utilities collector , process count is {self.p_count}, process type is {self.p_type}, process status is {self.p_status}
            Note : Process count cannot less than 1
    """

    def __repr__(self):
        return f"ProcessUtilities(p_type={self.p_type},p_count={self.p_count},p_status={self.p_status})"

    def collect_running_process(self) -> list:

        process_list = []
        process_objects = []
        for process in psutil.process_iter(
            attrs=["pid", "name", "status", "memory_info", "create_time"]
        ):
            try:
                info = process.info
                if info["status"] != self.p_status or info["memory_info"] is None:
                    continue
                process.cpu_percent(interval=None)
                process_objects.append(process)

            except (
                psutil.NoSuchProcess,
                psutil.ZombieProcess,
                psutil.AccessDenied,
            ):
                continue

        time.sleep(1)

        for process in process_objects:
            try:
                cpu = process.cpu_percent(interval=None)
                info = process.info
                if info["memory_info"] is None:
                    continue
                process_list.append(
                    {
                        "pid": info["pid"],
                        "name": info["name"],
                        "rss_memory_mb": info["memory_info"].rss / (1024**2),
                        "vms_memory_mb": info["memory_info"].vms / (1024**2),
                        "cpu_percent": cpu,
                        "create_time": info["create_time"],
                    }
                )
            except (
                psutil.NoSuchProcess,
                psutil.ZombieProcess,
                psutil.AccessDenied,
            ):
                continue
        final_list_process = sorted(
            process_list,
            reverse=True,
            key=lambda i: (
                i["cpu_percent"]
                if self.p_type == ProcessType("cpu")
                else i["rss_memory_mb"]
            ),
        )[: max(0, self.p_count)]
        return final_list_process

