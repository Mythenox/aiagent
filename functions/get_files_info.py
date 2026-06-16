import os
from google.genai import types


schema_get_files_info = types.FunctionDeclaration(
    name="get_files_info",
    description="Lists files in a specified directory relative to the working directory, providing file size and directory status",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "directory": types.Schema(
                type=types.Type.STRING,
                description="Directory path to list files from, relative to the working directory (default is the working directory itself)",
            ),
        },
    ),
)

def get_files_info(working_directory: str, directory: str = ".") -> str:
    try:
        working_dir_abs = os.path.abspath(working_directory)
        target_dir = os.path.normpath(os.path.join(working_dir_abs, directory))
        valid_target_dir = os.path.commonpath([working_dir_abs, target_dir]) == working_dir_abs

        if not valid_target_dir:
            return f'Error: Cannot list "{directory}" as it is outside the permitted working directory'
        elif not os.path.isdir(target_dir):
            return f'Error: "{directory}" is not a directory'
        else:
            dir_entries = os.listdir(target_dir)
            dir_info = ""
            for entry in dir_entries:
                try:
                    entry_path = os.path.join(target_dir, entry)
                    entry_size: int = os.path.getsize(entry_path)
                    entry_is_dir: bool = os.path.isdir(entry_path)
                    entry_info = f"- {entry}: file_size={entry_size} bytes, is_dir={entry_is_dir}\n"
                    dir_info += entry_info
                except Exception as e:
                    return f"Error: {e}"
            return dir_info.rstrip("\n")
        
    except Exception as e:
        return f"Error: {e}"
    
