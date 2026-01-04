import os, subprocess
from google.genai import types

def run_python_file(working_directory, file_path, args=None):
    try:
        if file_path[-3:] != ".py":
            return f'Error: "{file_path}" is not a Python file'
        abs_working_dir = os.path.abspath(working_directory)
        abs_file_path = os.path.normpath(os.path.join(abs_working_dir, file_path))
        if os.path.commonpath([abs_working_dir, abs_file_path]) != abs_working_dir:
            return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'
        if not os.path.isfile(abs_file_path):
            return f'Error: "{file_path}" does not exist or is not a regular file'
        command = ["python", abs_file_path]
        if args != None:
            command.extend(args)
        cp = subprocess.run(command, cwd = abs_working_dir, capture_output = True, timeout = 30, text = True)
        output_str = ""
        if cp.returncode != 0:
            output_str += "Process exited with code X\n"
        if cp.stdout == cp.stderr == None:
            output_str += "No output produced\n"
        if cp.stdout:
            output_str += "STDOUT: " + cp.stdout
        if cp.stderr:
            output_str += "STDERR: " + cp.stderr
        return output_str
    except Exception as e:
        return f"Error: executing Python file: {e}"

schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Executes python subrutine contained in provided file, if needed with a list of arguments.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="Path to a file containing python file to be executed.",
	    ),
            "args": types.Schema(
                type=types.Type.ARRAY,
		description="List of arguments to be added to the script when running subrutine.",
		items=types.Schema(
		    type=types.Type.STRING,
		    description="Single command-line argument.",
		),
            ),
        },
    ),
)
