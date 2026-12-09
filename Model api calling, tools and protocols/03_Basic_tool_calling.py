import json
import anthropic
from dotenv import load_dotenv
from rich import print as rprint

load_dotenv()

client = anthropic.Anthropic()
chat_history = []


tools = [
   {
        "name": "create_calendar_event",
        "description": "Create a calendar event with attendees and optional recurrence.",
        "input_schema": {
            "type": "object",
            "properties": {
                "title": {"type": "string"},
                "start": {"type": "string", "format": "date-time"},
                "end": {"type": "string", "format": "date-time"},
                "attendees": {
                    "type": "array",
                    "items": {"type": "string", "format": "email"},
                },
                "recurrence": {
                    "type": "object",
                    "properties": {
                        "frequency": {"enum": ["daily", "weekly", "monthly"]},
                        "count": {"type": "integer", "minimum": 1},
                    },
                },
            },
            "required": ["title", "start", "end"],
        },
    }
]

user_prompt = input("User: ")
    
chat_history.append({ "role": "user", "content": user_prompt})

message = client.messages.create(
    model="claude-haiku-5-5",
    tools=tools,
    max_tokens=1000,
    messages=chat_history,
    tool_choice={"type": "auto", "disable_parallel_tool_use": True},
    system="You are a personal assistant. You speak right to the point and hate using more words than necessary. You don't add details to your respones unless asked for."
)

chat_history.append({"role" : "assistant", "content" : message.content})

tool_use_id=""

for block in message.content:
    if block.type == "tool_use":
     tool_use_id = block.id


# The tool calling block can be seen by printint this

print()
rprint(message.content)
print()


# dummy tool call response 
result = {"event_id": "evt_123", "status": "created"}


chat_history.append(
   {
        "role": "user",
        "content": [
            {
                "type": "tool_result",
                "tool_use_id": tool_use_id,
                "content": json.dumps(result),
            }
        ],
    })

message = client.messages.create(
    model="claude-haiku-5-5",
    tools=tools,
    max_tokens=1000,
    messages=chat_history,
    tool_choice={"type": "auto", "disable_parallel_tool_use": True},
    system="You are a personal assistant. You speak right to the point and hate using more words than necessary. You don't add details to your respones unless asked for."
)


# final response of the model after it has received the tool calling response
print()
rprint(message.content)
print()