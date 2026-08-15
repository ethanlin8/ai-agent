import os

def get_files_info(working_directory: str, directory: str = ".") -> str:
    try:
        working_dir_abs = os.path.abspath(working_directory)
        target_dir = os.path.normpath(os.path.join(working_dir_abs, directory))
        if os.path.commonpath([working_dir_abs, target_dir]) != working_dir_abs:
            return f'Error: Cannot list "{directory}" as it is outside the permitted working directory'
        if not os.path.isdir(target_dir):
            return f'Error: "{directory}" is not a directory'
        output = [f"Result for '{directory}' directory:"]

        with os.scandir(target_dir) as entries:
            for entry in entries:
                name = entry.name
                file_size = entry.stat().st_size
                is_dir = False
                if entry.is_dir():
                    is_dir = True
                output.append(f"- {name}: file_size={file_size} bytes, is_dir={is_dir}")

        return "\n".join(output)
    except Exception as e:
        return f"ERROR: {str(e)}"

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
            "additionalProperties": False
        },
    },
}