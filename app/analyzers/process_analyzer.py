from app.collectors.processes import ProcessUtilities

process_utilities = ProcessUtilities(p_count=5, p_status="running", p_type="memory")


class ProcessAnalyzer:

    CPU_WARNING_THRESHOLD = 70
    CPU_CRITICAL_THRESHOLD = 90

    MEMORY_WARNING_THRESHOLD = 500
    MEMORY_CRITICAL_THRESHOLD = 1000

    def analyze_cpu(self, process: dict) -> dict:

        process_name = process["name"]
        pid = process["pid"]
        cpu_percentage = process["cpu_percent"]

        if cpu_percentage >= self.CPU_CRITICAL_THRESHOLD:
            severity = "critical"
            message = f"Process '{process_name}' (PID:{pid}) is consuming {cpu_percentage:.1f}% CPU. CPU utilization is critically high and requires immediate investigation."
        elif cpu_percentage >= self.CPU_WARNING_THRESHOLD:
            severity = "warning"
            message = f"Process '{process_name}' (PID:{pid}) is consuming {cpu_percentage:.1f}% CPU. CPU utilization is elevated and should be monitored."
        else:
            message = f"Process '{process_name}' (PID:{pid}) is consuming {cpu_percentage:.1f}% CPU. CPU utilization is within the acceptable threshold."
            severity = "normal"

        return {
            "pid": process["pid"],
            "name": process["name"],
            "metric": "cpu",
            "value": cpu_percentage,
            "severity": severity,
            "message": message,
        }

    def analyze_memory(self, process: dict) -> dict:
        memory = process["rss_memory_mb"]
        process_name = process["name"]
        pid = process["pid"]

        if memory >= self.MEMORY_CRITICAL_THRESHOLD:
            severity = "critical"
            message = f"Process '{process_name}' (PID: {pid}) is using {memory:.1f} MB of resident memory. Memory consumption is critically high and requires investigation."
        elif memory >= self.MEMORY_WARNING_THRESHOLD:
            severity = "warning"
            message = f"Process '{process_name}' (PID: {pid}) is using {memory:.1f} MB of resident memory. Memory consumption is elevated and should be monitored."
        else:
            message = f"Process '{process_name}' (PID: {pid}) is using {memory:.1f} MB of resident memory. Memory consumption is within the acceptable threshold."
            severity = "normal"

        return {
            "pid": process["pid"],
            "name": process["name"],
            "metric": "memory",
            "value": memory,
            "severity": severity,
            "message": message,
        }

    def analyze_processes(self, process_list: list) -> dict:
        if not isinstance(process_list, list):
            raise TypeError("process_list must be a list")

        analysed_process_list = []
        for process in process_list:

            cpu_info = self.analyze_cpu(process)
            if cpu_info["severity"] in ("critical", "warning"):
                analysed_process_list.append(cpu_info)
            memory_info = self.analyze_memory(process)
            if memory_info["severity"] in ("critical", "warning"):
                analysed_process_list.append(memory_info)

        calculate_specific_process_count = lambda input: sum(
            1 for item in analysed_process_list if item["severity"] == input
        )
        return {
            "total_processes_analyzed": len(process_list),
            "critical_count": calculate_specific_process_count("critical"),
            "warning_count": calculate_specific_process_count("warning"),
            # "normal_count": len(calculate_specific_process_count("normal")),
            "findings": analysed_process_list,
        }


collect_process = process_utilities.collect_running_process()

process_analyst = ProcessAnalyzer()
process_analyst.analyze_processes(process_list=collect_process)
