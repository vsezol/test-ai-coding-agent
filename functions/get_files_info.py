import os

from functions.sandbox import PathOutsideWorkingDirectory, resolve_within_working_dir

schema_get_files_info = {
    "type": "function",
    "function": {
        "name": "get_files_info",
        "description": "Lists files in a specified directory relative to the working directory, providing file size and directory status",
        "parameters": {
            "type": "object",
            "properties": {
                "directory": {
                    "type": "string",
                    "description": "Directory path to list files from, relative to the working directory (default is the working directory itself)",
                },
            },
        },
    },
}


def get_files_info(working_directory: str, directory: str = ".") -> str:
    try:
        target_dir = resolve_within_working_dir(working_directory, directory)
    except PathOutsideWorkingDirectory:
        return f'Error: Cannot list "{directory}" as it is outside the permitted working directory'

    try:
        if not os.path.isdir(target_dir):
            return f'Error: "{directory}" is not a directory'

        lines = []
        for entry in sorted(os.scandir(target_dir), key=lambda e: e.name):
            is_directory = entry.is_dir()
            size = 0 if is_directory else entry.stat().st_size
            lines.append(f"{entry.name}: file_size={size}, is_dir={is_directory}")

        return "\n".join(lines)

    except Exception as e:
        return f'Error: "{e}"'
