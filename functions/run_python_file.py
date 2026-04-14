import os
import subprocess

from google.genai import types

schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Runs a specific Python file.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        required=["file_path"],
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="File path of the Python file to open and run.",
            ),
            "args": types.Schema(
                type=types.Type.ARRAY,
                description="Optional arguments to pass into the Python file.",
                items=types.Schema(type=types.Type.STRING),
            ),
        },
    ),
)


def run_python_file(working_directory, file_path, args=None):
    absolute_path = os.path.abspath(working_directory)
    # print(f"absolute_path: {absolute_path}\n")
    target_dir = os.path.normpath(os.path.join(absolute_path, file_path))
    # print(f"target_dir: {target_dir}\n")
    valid_target_dir = os.path.commonpath([absolute_path, target_dir]) == absolute_path
    # print(f"valid_target_dir: {valid_target_dir}\n")
    if not valid_target_dir:
        return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory\n'
    if not os.path.isfile(target_dir):
        return f'Error: "{file_path}" does not exist or is not a regular file\n'
    if not file_path.endswith(".py"):
        return f'Error: "{file_path}" is not a Python file\n'
    command = ["python", target_dir]
    if args:
        command.extend(args)
    try:
        result = subprocess.run(command, capture_output=True, text=True, timeout=30)
        if result.returncode != 0:
            returncode = f"Process exited with code {result.returncode}.\n"
            if result.stdout == "" and result.stderr == "":
                return returncode + "No output produced"
            return returncode
        else:
            if result.stdout and not result.stderr:
                return f"STDOUT:\n\n{result.stdout}"
            elif not result.stdout and result.stderr:
                return f"STDERR:\n\n{result.stderr}"
            else:
                return f"STDOUT:\n\n{result.stdout}\nSTDERR:\n\n{result.stderr}"

    except:
        raise Exception(f"Error: executing Python file: {file_path}")
