
import os
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")
MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")

if not API_KEY:
    raise RuntimeError(
        "GEMINI_API_KEY is missing. Check your .env file."
    )

# One shared Gemini client
client = genai.Client(api_key=API_KEY)


def generate_gemini_response(
    prompt,
    system_instruction=None,
    json_mode=False,
    response_schema=None
):
    config_options = {
        "system_instruction": system_instruction,
        "temperature": 0.3,
        "max_output_tokens": 3000
    }

    if json_mode or response_schema is not None:
        config_options["response_mime_type"] = "application/json"

    if response_schema is not None:
        config_options["response_schema"] = response_schema

    config = types.GenerateContentConfig(**config_options)

    response = client.models.generate_content(
        model=MODEL,
        contents=prompt,
        config=config
    )

    if not response.text:
        raise RuntimeError("Gemini returned an empty response.")

    return response.text
