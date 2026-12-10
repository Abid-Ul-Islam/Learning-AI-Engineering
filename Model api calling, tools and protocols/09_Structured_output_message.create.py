import anthropic
from dotenv import load_dotenv
from rich import print as rprint
from pydantic import BaseModel, ConfigDict, Field
from typing import Literal

load_dotenv()

client = anthropic.Anthropic()


class Experience(BaseModel):
    model_config = ConfigDict(extra="forbid")

    company: str
    position: str
    duration_years: int | None = None


class Person(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: str
    age: int
    occupation: str
    skills: list[str]
    years_of_experience: int | None = None
    name: str = Field(pattern=r"^[A-Z][a-z]+$")
    programming_languages: list[str]
    experiences: list[Experience]
    employment_status: Literal["employed", "unemployed", "self-employed"]



message = client.messages.create(
    model="claude-haiku-5-5",
    max_tokens=1000,
    output_config={
        "format": {
            "type": "json_schema",
            "schema": Person.model_json_schema(),
        }
    },
    messages=[
    {
        "role": "user",
        "content": f"""
        Extract the person's information from this text.

        Instructions:
        - Extract all explicitly mentioned technical skills.
        - Extract all explicitly mentioned programming languages
          and frameworks.
        - Do not invent information.
        - If information is unavailable, use null for nullable
          fields and an empty list for list fields.

        Text:
        Emily is a Software Engineer. She is 17 years old.
        She primarily works with Python, FastAPI, PostgreSQL, and Redis.

        She worked at DataWorks for two years as a Junior Developer in the past.

        She enjoys working on backend systems and database optimization.
        """
    }]
)


#rprint(Person.model_json_schema())
model_response = ""
for block in message.content:
    if block.type == "text":
        model_response += block.text

person = Person.model_validate_json(model_response)
rprint(person)


# Emily recently joined BrightTech as a Software Engineer.
# She primarily works with Python, FastAPI, PostgreSQL, and Redis.

# Before joining BrightTech, she worked at DataWorks for two years
# as a Junior Developer.

# She enjoys working on backend systems and database optimization.