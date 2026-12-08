import anthropic
from dotenv import load_dotenv

load_dotenv()

client = anthropic.Anthropic()
chat_history = []


while True :
    user_prompt = input("User: ")
    
    if user_prompt == "exit":
        break

    chat_history.append({ "role": "user", "content": user_prompt})

    message = client.messages.create(
        model="claude-haiku-5-5",
        max_tokens=1000,
        messages=chat_history,
        system="You are a personal assistant. You speak right to the point and hate using more words than necessary. You don't add details to your respones unless asked for."
    )
    
    model_response = ""
    for block in message.content:
        if block.type == "text":
            model_response += block.text

    chat_history.append({ "role": "assistant", "content": model_response})
    print(f"""Response: {model_response}""")