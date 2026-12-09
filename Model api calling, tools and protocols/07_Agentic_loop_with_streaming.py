import json
import asyncio
import anthropic
from dotenv import load_dotenv
from rich import print as rprint

load_dotenv()
client = anthropic.AsyncAnthropic()

chat_history = []

async def get_weather(location):
    return f"{location}: 68°F, partly cloudy"


async def get_time(timezone):
    return f"{timezone}: 5:30 PM"


async def execute_tool(tool_use):
    config = tool_registry.get(tool_use["name"])

    if config is None:
        raise ValueError(f"Unknown tool: {tool_use['name']}")

    return await config["function"](**tool_use["input"])

async def make_request():

    tool_uses = []

    async with client.messages.stream(
        model="claude-haiku-5-5",
        max_tokens=1024,
        messages=chat_history,
        tools=tools
    ) as stream:
        
        tool_id = None
        tool_name = None
        tool_input = ""

        async for event in stream:

            if event.type == "content_block_start":
                if event.content_block.type == "tool_use":
                    tool_id = event.content_block.id
                    tool_name = event.content_block.name
                    tool_input = ""

            elif event.type == "content_block_delta":

                if event.delta.type == "text_delta":
                    print(event.delta.text, end="", flush=True)

                elif tool_name and event.delta.type == "input_json_delta":
                    tool_input += event.delta.partial_json

            elif event.type == "content_block_stop":
                if tool_name is not None:
                    parsed_input = json.loads(tool_input)

                    tool_uses.append({
                        "id": tool_id,
                        "name": tool_name,
                        "input": parsed_input
                    })

                    tool_id = None
                    tool_name = None
                    tool_input = ""

        response = await stream.get_final_message()
    
    return response , tool_uses

def append_user_message(message):
   chat_history.append({ "role": "user", "content": message})

def append_model_response(response):
    chat_history.append({ "role": "assistant", "content": response})


tool_registry = {
    "get_weather": {
        "function": get_weather,
        "description": "Get the current weather in a location",
        "input_schema": {
            "type": "object",
            "properties": {
                "location": {"type": "string"}
            },
            "required": ["location"]
        }
    },
    "get_time": {
        "function": get_time,
        "description": "Get the current time in a timezone",
        "input_schema": {
            "type": "object",
            "properties": {
                "timezone": {"type": "string"}
            },
            "required": ["timezone"]
        }
    }
}

tools = [
    {
        "name": name,
        "description": config["description"],
        "input_schema": config["input_schema"]
    }
    for name, config in tool_registry.items()
]
async def main():

 while True :
    print()
    user_prompt = input("User: ")
    
    if user_prompt == "exit":
        break
    
    append_user_message(user_prompt);

    response, tool_uses = await make_request()

    while response.stop_reason == "tool_use":
        append_model_response(response.content)

        tool_results=[]
        coroutines = [
            execute_tool(tool_use)
            for tool_use in tool_uses
        ]

        results = await asyncio.gather(*coroutines)

        for tool_use, result in zip(tool_uses, results):
            tool_results.append({
                "type": "tool_result",
                "tool_use_id": tool_use["id"],
                "content": str(result)
            })
        
        append_user_message(tool_results)
        response, tool_uses = await make_request()

    append_model_response(response.content)

if __name__ == "__main__":
    asyncio.run(main())
