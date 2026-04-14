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
                description="Directory path to list files from, relative to the working directory (default is the working directory itself). Use '.' for the root/current working directory.",
            ),
        },
    ),
)


def get_files_info(working_directory, directory="."):
    absolute_path = os.path.abspath(working_directory)
    # print(f"absolute_path: {absolute_path}\n")
    target_dir = os.path.normpath(os.path.join(absolute_path, directory))
    # print(f"target_dir: {target_dir}\n")
    valid_target_dir = os.path.commonpath([absolute_path, target_dir]) == absolute_path
    # print(f"valid_target_dir: {valid_target_dir}\n")
    # if directory == ".":
    #     # print("Result for current directory:\n")
    # else:
    #     print(f"Result for '{directory}' directory:\n")
    if not valid_target_dir:
        print(
            f'Error: Cannot list "{directory}" as it is outside the permitted working directory'
        )
        print("\n=====================================================")
        return f'Error: Cannot list "{directory}" as it is outside the permitted working directory'
    if not os.path.isdir(target_dir):
        return f'Error: "{target_dir}" is not a directory'
    try:
        files_info = []
        for filename in os.listdir(target_dir):
            full_path = os.path.join(target_dir, filename)
            size = os.path.getsize(full_path)
            is_dir = os.path.isdir(full_path)
            files_info.append(f"- {filename}: file_size={size}, is_dir={is_dir}")
        return "\n".join(files_info)
    except:
        raise Exception(
            "Error: there was an error when trying to iterate through files in the directory."
        )
