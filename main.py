import argparse
import os
import sys

from dotenv import load_dotenv
from google import genai
from google.genai import types

from call_function import available_functions, call_function
from prompts import system_prompt

load_dotenv()
api_key = os.environ.get("GEMINI_API_KEY")
if api_key is None:
    raise RuntimeError("API key not found")


client = genai.Client(api_key=api_key)


def main():
    print("\nHello from Stephanie, the fabulous AI agent!\n")
    parser = argparse.ArgumentParser(description="Chatbot")
    parser.add_argument("user_prompt", type=str, help="User prompt")
    parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
    # parser.add_argument("user_prompt", nargs="?", help="User prompt")
    args = parser.parse_args()
    # Now we can access `args.user_prompt`
    if args.user_prompt is None:
        args.user_prompt = input("\nEnter prompt:\n\n")
    messages = [types.Content(role="user", parts=[types.Part(text=args.user_prompt)])]
    for _ in range(20):
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=messages,
            config=types.GenerateContentConfig(
                tools=[available_functions],
                system_instruction=system_prompt,
                temperature=0,
            ),
        )
        if response.candidates is not None:
            for item in response.candidates:
                if item.content is not None:
                    messages.append(item.content)
        if response.usage_metadata is None:
            raise RuntimeError("No usage metadata available.")
        if args.verbose:
            print(f"\nUser prompt: {args.user_prompt}\n")
            print(f"Prompt tokens: {response.usage_metadata.prompt_token_count}\n")
            print(
                f"Response tokens: {response.usage_metadata.candidates_token_count}\n"
            )
        if response.function_calls is not None:
            function_results = []
            for function_call in response.function_calls:
                # print(f"\nCalling function: {function_call.name}({function_call.args})\n")
                function_call_result = call_function(function_call, args.verbose)
                if not function_call_result.parts:
                    raise Exception("Error: function_call_result.parts is empty")
                if function_call_result.parts[0].function_response is None:
                    raise Exception(
                        "Error: function_call_result.parts[0].function_response is None"
                    )
                if function_call_result.parts[0].function_response.response is None:
                    raise Exception(
                        "Error: function_call_result.parts[0].function_response.response is None"
                    )
                if args.verbose:
                    print(
                        f"-> {function_call_result.parts[0].function_response.response}"
                    )
                function_results.append(function_call_result.parts[0])
                messages.append(types.Content(role="user", parts=function_results))

        else:
            print(f"Response:\n\n{response.text}\n")
            return

    sys.exit(
        "Error: Maximum number of iterations is reached and the model still hasn't produced a final response\n"
    )


if __name__ == "__main__":
    main()
