import os

from google.genai import types

from config import MAX_CHARACTERS

schema_get_file_content = types.FunctionDeclaration(
    name="get_file_content",
    description="Gets content from a file.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        required=["file_path"],
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="File path of the file to open and get the contents from.",
            ),
        },
    ),
)


def get_file_content(working_directory, file_path):
    absolute_path = os.path.abspath(working_directory)
    # print(f"absolute_path: {absolute_path}\n")
    target_dir = os.path.normpath(os.path.join(absolute_path, file_path))
    # print(f"target_dir: {target_dir}\n")
    valid_target_dir = os.path.commonpath([absolute_path, target_dir]) == absolute_path
    # print(f"valid_target_dir: {valid_target_dir}\n")
    if not valid_target_dir:
        return f'Error: Cannot read "{file_path}" as it is outside the permitted working directory'
    if not os.path.isfile(target_dir):
        return f'Error: File not found or is not a regular file: "{file_path}"'
    try:
        with open(target_dir, "r") as file:
            contents = file.read(MAX_CHARACTERS)
            if file.read(1):
                contents += (
                    f'[...File "{target_dir}" truncated at {MAX_CHARACTERS} characters]'
                )
            return contents
    except:
        raise Exception("Error: There was an error in the open file_path section.")
