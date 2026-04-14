import os

from google.genai import types

schema_write_file = types.FunctionDeclaration(
    name="write_file",
    description="Writes content to a specific file (note: will overwrite).",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        required=["file_path", "content"],
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="File path of the file to write to.",
            ),
            "content": types.Schema(
                type=types.Type.STRING,
                description="The content to write to the file.",
            ),
        },
    ),
)


def write_file(working_directory, file_path, content):
    absolute_path = os.path.abspath(working_directory)
    # print(f"absolute_path: {absolute_path}\n")
    target = os.path.normpath(os.path.join(absolute_path, file_path))
    # print(f"target: {target}\n")
    valid_target_dir = os.path.commonpath([absolute_path, target]) == absolute_path
    # print(f"valid_target_dir: {valid_target_dir}\n")
    if not valid_target_dir:
        return f'Error: Cannot write to "{file_path}" as it is outside the permitted working directory'
    if os.path.isdir(target):
        return f'Error: Cannot write to "{file_path}" as it is a directory'
    os.makedirs(absolute_path, exist_ok=True)
    try:
        with open(target, "w") as file:
            file.write(content)
            return f'Successfully wrote to "{file_path}" ({len(content)} characters written)\n'
    except:
        raise Exception(
            "Error: There was an error when trying to open and/or write to the file."
        )
