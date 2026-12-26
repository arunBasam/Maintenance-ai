"""Thin wrapper around the Cohere API, so the provider can be swapped in one place."""
import os

from dotenv import load_dotenv

load_dotenv()


def chat(system: str, user: str, json_mode: bool = False) -> str:
    import cohere

    api_key = os.getenv("COHERE_API_KEY")
    if not api_key:
        raise RuntimeError("COHERE_API_KEY is not set. Copy .env.example to .env and add your key.")
    extra = {"response_format": {"type": "json_object"}} if json_mode else {}
    response = cohere.ClientV2(api_key=api_key).chat(
        model=os.getenv("COHERE_MODEL", "command-a-03-2025"),
        temperature=0,
        messages=[{"role": "system", "content": system},
                  {"role": "user", "content": user}],
        **extra,
    )
    return response.message.content[0].text
