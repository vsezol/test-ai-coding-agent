import argparse
import sys

from openai import OpenAI

import config
from call_function import available_functions, call_function
from prompts import system_prompt


def main() -> None:
    parser = argparse.ArgumentParser(description="AI Code Assistant")
    parser.add_argument("user_prompt", type=str, help="Prompt to send to the LLM")
    parser.add_argument(
        "--verbose", action="store_true", help="Enable verbose output"
    )
    parser.add_argument(
        "--working-dir",
        default=config.WORKING_DIRECTORY,
        help="Directory the agent is sandboxed to (default: %(default)s)",
    )
    args = parser.parse_args()

    client = OpenAI(
        base_url=config.LLM_BASE_URL,
        api_key=config.require_api_key(),
    )
    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": args.user_prompt},
    ]
    if args.verbose:
        print(f"User prompt: {args.user_prompt}\n")

    for _ in range(config.MAX_ITERATIONS):
        done = generate_content(client, messages, args.working_dir, args.verbose)
        if done:
            break
    else:
        print(
            f"Maximum iterations ({config.MAX_ITERATIONS}) reached "
            "without a final response."
        )
        sys.exit(1)


def generate_content(
    client: OpenAI, messages: list, working_directory: str, verbose: bool
) -> bool:
    response = client.chat.completions.create(
        model=config.LLM_MODEL,
        messages=messages,
        tools=available_functions,
        temperature=0,
    )

    if not response.usage:
        raise RuntimeError("API response appears to be malformed")

    if verbose:
        print("Prompt tokens:", response.usage.prompt_tokens)
        print("Response tokens:", response.usage.completion_tokens)

    message = response.choices[0].message
    messages.append(message)

    tool_calls = message.tool_calls or []
    if not tool_calls:
        print("Final response:")
        print(message.content)
        return True

    for tool_call in tool_calls:
        result_message = call_function(tool_call, working_directory, verbose)
        if not result_message.get("content"):
            raise RuntimeError("Function call returned no content")
        if verbose:
            print(f"-> {result_message['content']}")
        messages.append(result_message)

    return False


if __name__ == "__main__":
    main()
