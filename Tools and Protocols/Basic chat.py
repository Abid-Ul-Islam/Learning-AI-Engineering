import anthropic
from dotenv import load_dotenv

load_dotenv()

client = anthropic.Anthropic()

message = client.messages.create(
    model="claude-opus-5-5",
    max_tokens=1000,
    messages=[
        {
            "role": "user",
            "content": "what is 2 + 2?",
        }
    ],
)

for block in message.content:
    if block.type == "text":
        print(block.text)