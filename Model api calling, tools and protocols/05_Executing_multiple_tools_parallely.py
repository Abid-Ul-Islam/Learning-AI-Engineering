import json
import asyncio
import anthropic
from dotenv import load_dotenv
from rich import print as rprint

load_dotenv()
client = anthropic.AsyncAnthropic()

async def get_weather(location):
    print(f"Fetching weather: {location}")

    await asyncio.sleep(3)

    return f"{location}: 68°F, partly cloudy"


async def get_time(timezone):
    print(f"Fetching time: {timezone}")

    await asyncio.sleep(2)

    return f"{timezone}: 5:30 PM"


async def execute_tool(tool_use):
    if tool_use.name == "get_weather":
        return await get_weather(tool_use.input["location"])

    elif tool_use.name == "get_time":
        return await get_time(tool_use.input["timezone"])



# Define tools
tools = [
    {
        "name": "get_weather",
        "description": "Get the current weather in a given location",
        "input_schema": {
            "type": "object",
            "properties": {
                "location": {
                    "type": "string",
                    "description": "The city and state, e.g. San Francisco, CA",
                }
            },
            "required": ["location"],
        },
    },
    {
        "name": "get_time",
        "description": "Get the current time in a given timezone",
        "input_schema": {
            "type": "object",
            "properties": {
                "timezone": {
                    "type": "string",
                    "description": "The timezone, e.g. America/New_York",
                }
            },
            "required": ["timezone"],
        },
    },
]

async def main():

# Conversation with parallel tool calls
    messages = [
        {
            "role": "user",
            "content": "What's the weather in SF and what time is it there?",
        }
    ]

    # Make initial request
    response = client.messages.create(
        model="claude-haiku-5-5", max_tokens=1024, messages=messages, tools=tools
    )

    # Check for parallel tool calls
    tool_uses = [block for block in response.content if block.type == "tool_use"]
    print(f"\n✓ Claude made {len(tool_uses)} tool calls")

    if len(tool_uses) > 1:
        print("✓ Parallel tool calls detected!")
        for tool in tool_uses:
            print(f"  - {tool.name}: {tool.input}")
    else:
        print("✗ No parallel tool calls detected")

    # Executing tools parallely
    tool_results=[]
    coroutines = [
        execute_tool(tool_use)
        for tool_use in tool_uses
    ]

    results = await asyncio.gather(*coroutines)

    for tool_use, result in zip(tool_uses, results):
        tool_results.append({
            "type": "tool_result",
            "tool_use_id": tool_use.id,
            "content": str(result)
        })


    # Continue conversation with tool results
    messages.extend(
        [
            {"role": "assistant", "content": response.content},
            {"role": "user", "content": tool_results},  # All results in one message!
        ]
    )

    # Get final response
    print("\nGetting final response...")
    final_response = client.messages.create(
        model="claude-haiku-5-5", max_tokens=1024, messages=messages, tools=tools
    )

    final_text = next(
        block.text for block in final_response.content if block.type == "text"
    )
    print(f"\nClaude's response:\n{final_text}")

if __name__ == "__main__":
    asyncio.run(main())
