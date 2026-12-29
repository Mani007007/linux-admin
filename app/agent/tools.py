from app.collectors.processes import ProcessUtilities
from app.collectors.system_info import get_system_info
from app.collectors.storage import (
    find_large_files as collect_large_files,
    find_duplicate_files,
)
from google.genai import types

from pathlib import Path


def find_large_files(min_size_mb: int, directory: str) -> list:
    directory_path = Path(directory).expanduser()

    if not directory_path.exists():
        raise ValueError("Directory does not exist")

    if not directory_path.is_dir():
        raise ValueError("Provided path is not a directory")
    print("directory_path", directory_path)

    result = collect_large_files(directory=directory_path, min_size_mb=min_size_mb)
    return [str(file_path) for file_path in result]


def get_top_processes(count: int, process_status: str, process_type: str) -> list:
    process_details = ProcessUtilities(
        p_count=count, p_status=process_status, p_type=process_type
    )

    return process_details.collect_running_process()


def get_system_information():
    return get_system_info()


TOOL_REGISTRY = {
    "get_top_processes": get_top_processes,
    "get_system_information": get_system_information,
    "find_large_files": find_large_files,
}


TOOLS = [
    types.Tool(
        function_declarations=[
            types.FunctionDeclaration(
                name="find_large_files",
                description="Finds files larger than the specified minimum size in a directory.",
                parameters_json_schema={
                    "type": "object",
                    "properties": {
                        "min_size_mb": {
                            "type": "integer",
                            "description": "Minimum file size in MB.",
                            "minimum": 1,
                        },
                        "directory": {
                            "type": "string",
                            "description": "Absolute directory path to scan. Note If user forget to enter the specific file path ask user about the path",
                        },
                    },
                    "required": ["min_size_mb", "directory"],
                },
            )
        ]
    ),
    types.Tool(
        function_declarations=[
            types.FunctionDeclaration(
                name="get_top_processes",
                description="Collects processes sorted by CPU or memory usage.",
                parameters_json_schema={
                    "type": "object",
                    "properties": {
                        "count": {
                            "type": "integer",
                            "description": "Number of processes to retrieve",
                            "minimum": 1,
                        },
                        "process_status": {
                            "type": "string",
                            "enum": [
                                "running",
                                "sleeping",
                                "disk-sleep",
                                "stopped",
                                "zombie",
                            ],
                        },
                        "process_type": {"type": "string", "enum": ["cpu", "memory"]},
                    },
                    "required": ["count", "process_status", "process_type"],
                },
            )
        ]
    ),
    types.Tool(
        function_declarations=[
            types.FunctionDeclaration(
                name="get_system_information",
                description="Collect the system information.",
                # parameters_json_schema={
                #     "type": "object",
                #     "properties": {
                #         "count": {
                #             "type": "integer",
                #             "description": "Number of processes to retrieve",
                #             "minimum": 1,
                #         },
                #         "process_status": {"type": "string", "enum": ["running"]},
                #         "process_type": {"type": "string", "enum": ["cpu", "memory"]},
                #     },
                #     "required": ["count", "process_status", "process_type"],
                # },
            )
        ]
    ),
]
