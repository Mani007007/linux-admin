import psutil


def terminate_process(pid: int, created_time: float):
    try:
        process = psutil.Process(pid)

        # Validate process identity first
        if created_time != process.create_time():
            return {
                "status": "failed",
                "message": "Process identity mismatch. Termination cancelled.",
            }

        if not process.is_running():
            return {"status": "success", "message": "Process is already stopped."}

        if process.status() == psutil.STATUS_ZOMBIE:
            return {
                "status": "success",
                "message": "Process has already exited and is a zombie.",
            }

        # Graceful termination
        process.terminate()
        process.wait(timeout=5)

        return {
            "status": "success",
            "message": f"Process {pid} terminated successfully.",
        }

    except psutil.NoSuchProcess:
        return {"status": "success", "message": "Process no longer exists."}

    except psutil.AccessDenied:
        return {"status": "failed", "message": f"Access denied for process {pid}."}

    except psutil.TimeoutExpired:
        return {
            "status": "failed",
            "message": f"Process {pid} did not terminate within 5 seconds.",
        }
