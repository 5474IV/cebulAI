import os
from google.genai import types

MAX_CHARS = 10000
def get_file_content(working_directory, file_path):
    try:
        abs_working_dir = os.path.abspath(working_directory)
        target_file = os.path.normpath(os.path.join(abs_working_dir, file_path))
        if os.path.commonpath([abs_working_dir, target_file]) != abs_working_dir:
            return f'Error: Cannot read "{file_path}" as it is outside the permitted working directory'
        if not os.path.isfile(target_file):
            return f'Error: File not found or is not a regular file: "{file_path}"'
        file_str = ""
        with open(target_file, "r") as f:
            file_str = f.read(MAX_CHARS)
            if f.read(1):
                file_str += f'[...File "{file_path}" truncated at {MAX_CHARS} characters]'
        return file_str
    except Exception as e:
        return f"Error listing files: {e}"

schema_get_file_content = types.FunctionDeclaration(
    name="get_file_content",
    description="Displayes content of a text file up to MAX_CHARS characters.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="Path to the file which content should be returned.",
            ),
        },
    ),
)
