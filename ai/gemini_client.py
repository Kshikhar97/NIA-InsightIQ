# ---------------------------------------------------
# Central Gemini API client.
#
# Handles:
# - API initialization
# - Model fallback
# - Rate limit recovery
# ---------------------------------------------------

import os

from dotenv import load_dotenv

from openai import OpenAI


load_dotenv()
GEMINI_BASE_URL = "https://generativelanguage.googleapis.com/v1beta/openai/"

google_api_key = os.getenv("GEMINI_API_KEY")

client = OpenAI(base_url=GEMINI_BASE_URL, api_key=google_api_key)

MODELS = [
    "gemini-2.5-flash",
    "gemini-2.5-flash-lite",
]

def call_gemini_with_fallback(messages):

    models = [
        "gemini-2.5-flash",
        "gemini-2.5-flash-lite",
    ]

    last_error = None

    for model in models:

        try:

            response = client.chat.completions.create(
            model=model,
            messages=messages
        )

            print(f"Using model: {model}")

            return response

        except Exception as e:

            print(f"Failed model {model}: {e}")

            last_error = e

            if "429" in str(e):
                continue

            continue

    raise Exception(
        f"All Gemini fallback models failed.\n{last_error}"
    )