import anthropic
from pydantic import BaseModel
from dotenv import load_dotenv
from rich import print as rprint

load_dotenv()

client = anthropic.Anthropic()


class Experience(BaseModel):
    company: str
    position: str
    duration_years: int | None = None


class Person(BaseModel):
    name: str
    age: int | None = None
    occupation: str
    skills: list[str]
    is_employeed: bool
    years_of_experience: int | None = None
    programming_languages: list[str]
    experiences: list[Experience]


message = client.messages.parse(
    model="claude-haiku-5-5",
    max_tokens=1000,
    output_format=Person,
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
        Emily recently joined BrightTech as a Software Engineer.
        She primarily works with Python, FastAPI, PostgreSQL, and Redis.

        Before joining BrightTech, she worked at DataWorks for two years
        as a Junior Developer.

        She enjoys working on backend systems and database optimization.
        """
    }]
)


person = message.parsed_output
#rprint(person)
rprint(Person.model_json_schema())