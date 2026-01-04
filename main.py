import os, sys
import argparse

from dotenv import load_dotenv
from google import genai
from google.genai import types
from prompts import *
from functions.get_files_info import *
from functions.get_file_content import *
from functions.run_python_file import *
from functions.write_file import *
from functions.call_function import *

MAX_ITERATIONS = 20

available_functions = types.Tool(
    function_declarations=[schema_get_files_info, schema_get_file_content, schema_run_python_file, schema_write_file],
)

def main():
    load_dotenv()
    api_key = os.environ.get("GEMINI_API_KEY")
    if api_key == None:
        raise RuntimeError("API Key not found")
    client = genai.Client(api_key = api_key)
    
    parser = argparse.ArgumentParser(description="Chatbot")
    parser.add_argument("user_prompt", type=str, help="User prompt")
    parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
    args = parser.parse_args()

    messages = [types.Content(role="user", parts=[types.Part(text=args.user_prompt)])]
    config=types.GenerateContentConfig(
    tools=[available_functions], system_instruction=system_prompt
    )
    if args.verbose:
        print(f"User prompt: {args.user_prompt}")
    
    for _ in range(MAX_ITERATIONS):
        if generate_content(client, messages, config, args.verbose):
            return
    print("Maximum number of iterations reached with no final answer.")
    sys.exit(1)
    
def generate_content(client, messages, config, verbose):
    r = client.models.generate_content(model = "gemini-2.5-flash", contents = messages, config = config)
    if r.usage_metadata == None:
        raise RuntimeError("No metadata returned")
    if verbose:
        print(f"Prompt tokens: {r.usage_metadata.prompt_token_count}\nResponse tokens: {r.usage_metadata.candidates_token_count}")
    if not r.function_calls:
        print("Response:\n" + r.text)
        return True
    for candidate in r.candidates:
        messages.append(candidate.content)
        
    function_responses = []
    for func in r.function_calls:
        print(f"Calling function: {func.name}({func.args})")
        function_call_result = call_function(func, verbose)
        if not function_call_result or not function_call_result.parts:
            raise Exception("Function call result .parts None.")
        if not function_call_result.parts[0].function_response:
            raise Exception("function_call_result.parts[0].function_response None")
        if not function_call_result.parts[0].function_response.response:
            raise Exception("function_call_result.parts[0].function_response.response None")
        if verbose:
            print(f"-> {function_call_result.parts[0].function_response.response}")
        function_responses.append(function_call_result.parts[0])
    messages.append(types.Content(role="user", parts=function_responses))
    return False
    
if __name__ == "__main__":
    main()
