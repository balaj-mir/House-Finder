import os
from dotenv import load_dotenv
from openai import OpenAI
from pydantic import ValidationError
from schema import Result

BASE_DIR = os.path.dirname(__file__)
load_dotenv(os.path.join(BASE_DIR, ".env"))
PROMPT_PATH = os.path.join(BASE_DIR, "prompt.txt")
DEFAULT_BASE_URL = "https://generativelanguage.googleapis.com/v1beta/openai/"
DEFAULT_MODEL = "gemini-3.5-flash-lite"


def ask_model(messages, api_key=None):
    client = OpenAI(
        api_key=api_key or os.getenv("API_KEY") or os.getenv("GEMINI_API_KEY"),
        base_url=os.getenv("BASE_URL") or DEFAULT_BASE_URL,
        timeout=30,
        max_retries=2,
    )
    reply = client.chat.completions.create(
        model=os.getenv("MODEL") or DEFAULT_MODEL,
        messages=messages,
        response_format={"type": "json_object"},
    )
    return reply.choices[0].message.content


def analyze_listing(text, api_key=None):
    with open(PROMPT_PATH, encoding="utf-8") as file:
        prompt = file.read()
    messages = [
        {"role": "system", "content": prompt},
        {"role": "user", "content": text},
    ]
    answer = ask_model(messages, api_key=api_key)
    try:
        return Result.model_validate_json(answer)
    except ValidationError as error:
        messages.append({"role": "assistant", "content": answer})
        messages.append(
            {"role": "user", "content": f"Fix this and reply with JSON only: {error}"}
        )
        answer = ask_model(messages, api_key=api_key)
        return Result.model_validate_json(answer)
