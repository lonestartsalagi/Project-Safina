import os
import argparse
from call_function import available_functions, call_function
from prompts import system_prompt
from dotenv import load_dotenv
from google import genai
from google.genai import types

parser = argparse.ArgumentParser(description="Chatbot")
parser.add_argument("user_prompt", type=str, help="User prompt")
parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
args = parser.parse_args()

load_dotenv()
api_key = os.environ.get("GEMINI_API_KEY")

if api_key is None:
    raise RuntimeError("GEMINI_API_KEY not found in environment variables")

client = genai.Client(api_key=api_key)

messages = [
    types.Content(
        role="user",
        parts=[types.Part(text=args.user_prompt)]
    )
]

for _ in range(20):
    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=messages,
        config=types.GenerateContentConfig(
            tools=[available_functions],
            system_instruction=system_prompt,
            temperature=0
        ),
    )

    # ✅ Add model responses to conversation
    if response.candidates:
        for candidate in response.candidates:
            if candidate.content:
                messages.append(candidate.content)

    function_responses = []

    # ✅ If model wants to call functions
    if response.function_calls:
        for function_call in response.function_calls:
            function_call_result = call_function(function_call, args.verbose)

            if not function_call_result.parts:
                raise RuntimeError("No parts in function response")

            if function_call_result.parts[0].function_response is None:
                raise RuntimeError("Missing function_response")

            if function_call_result.parts[0].function_response.response is None:
                raise RuntimeError("Missing response data")

            function_responses.append(function_call_result.parts[0])

            if args.verbose:
                print(f"-> {function_call_result.parts[0].function_response.response}")

        # ✅ Feed tool results back to model
        messages.append(
            types.Content(role="user", parts=function_responses)
        )

    else:
        # ✅ FINAL ANSWER → EXIT LOOP
        print("Response:")
        print(response.text)
        break

else:
    print("Error: Agent did not complete within 20 iterations")
