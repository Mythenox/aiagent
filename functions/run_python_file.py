import os, subprocess, io

from google.genai import types


schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Exectute specified Python file within working directory, reporting exit code, stdout, stderr on successful execution, or exception on failure",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="Directory path of Python file to be executed, relative to the working directory",
            ),
            "args": types.Schema(
                type=types.Type.ARRAY,
                items=types.Schema(
                    type=types.Type.STRING,
                    description="Argument to be passed to the specified Python file to be executed",
                ),
            ),
        },
        required=["file_path",]
    ),
)


def run_python_file(
        working_directory: str, file_path: str, args: list[str] | None = None
) -> str:
    try:
        working_dir_abs = os.path.abspath(working_directory)
        file_dir = "/".join(file_path.split("/")[:-1]) # extract everything up to the actual filename
        target_dir = os.path.normpath(os.path.join(working_dir_abs, file_dir)) # target path without actual filename
        target_path = os.path.normpath(os.path.join(working_dir_abs, file_path)) # target path with filename

        valid_target_path = os.path.commonpath([working_dir_abs, target_dir]) == working_dir_abs

        if not valid_target_path:
            return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'
        elif not os.path.isfile(target_path):
            return f'Error: "{file_path}" does not exist or is not a regular file'
        elif file_path[-3:] != ".py":
            return f'Error: "{file_path}" is not a Python file'
        
        command = ["python", target_path]
        if args:
            command.extend(args)

        try:
            result = subprocess.run(
                command, 
                cwd=working_directory, 
                capture_output=True, 
                text=True,
                timeout=30
            )
            output = f"Process exited with code {result.returncode}"
            if not result.stdout and not result.stderr:
                output += "\nNo output produced"
            if result.stdout:
                output += f"\nSTDOUT: {result.stdout}"
            if result.stderr:
                output += f"\nSTDERR: {result.stderr}"
            return output
        except Exception as e:
            return f'Error: executing Python file: {e}'
        
    except Exception as e:
        return f"Error: {e}"