import os
import sys
from dotenv import load_dotenv
from openai import OpenAI
import argparse
from prompts import system_prompt
from call_functions import available_functions, call_function
from config import MAX_ITERATIONS

def main():
    load_dotenv()
    api_key = os.environ.get("OPENROUTER_API_KEY")
    if api_key is None:
        raise RuntimeError("key not found")
    
    client = OpenAI(
        base_url="https://openrouter.ai/api/v1",
        api_key=api_key,
    )
    
    parser = argparse.ArgumentParser(description="Chatbot")
    parser.add_argument("user_prompt", type=str, help="User prompt")
    parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
    args = parser.parse_args()

    messages = [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": args.user_prompt}
                ]
    
    for _ in range(MAX_ITERATIONS):
        response = client.chat.completions.create(
            model="openrouter/free",
            messages=messages,
            tools=available_functions
        )
        if response.usage is None:
            raise RuntimeError("failed API request")
        if response.choices[0].message.tool_calls: 
            for tool_call in response.choices[0].message.tool_calls:
                result_message = call_function(tool_call, args.verbose)
                if not result_message["content"]:
                    raise Exception("content is empty")
                if args.verbose:
                    print(f"-> {result_message['content']}")
                messages.append(response.choices[0].message)
                messages.append(result_message)
        elif args.verbose:
            print(f"User prompt: {response.choices[0].message.content}")
            print(f"Prompt tokens: {response.usage.prompt_tokens}")
            print(f"Response tokens: {response.usage.completion_tokens}")
            return
        else:
            print(response.choices[0].message.content)
            return
    print(f"maximum number of iterations reached ({MAX_ITERATIONS})")
    sys.exit(1)

if __name__ == "__main__":
    main()
