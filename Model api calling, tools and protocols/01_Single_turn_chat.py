import anthropic
from dotenv import load_dotenv

load_dotenv()

client = anthropic.Anthropic()

user_message = input()

message = client.messages.create(
    model="claude-haiku-5-5",
    max_tokens=1000,
    messages=[
        {
            "role": "user",
            "content": user_message,
        }
    ],
)

for block in message.content:
    if block.type == "text":
        print(block.text)