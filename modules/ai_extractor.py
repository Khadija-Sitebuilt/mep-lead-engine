import json
import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

def _env_float(name: str, default: float) -> float:
    try:
        return float(os.getenv(name, default))
    except (TypeError, ValueError):
        return default


groq_key = os.getenv("GROQ_API_KEY")
if not groq_key:
    raise RuntimeError(
        "GROQ_API_KEY is not set. Add it to .env or your environment."
    )

client = OpenAI(
    api_key=groq_key,
    base_url=os.getenv("GROQ_BASE_URL", "https://api.groq.com/openai/v1"),
)
_model = os.getenv("GROQ_MODEL", "llama-3.1-8b-instant")
_temperature = _env_float("GROQ_TEMPERATURE", 0.2)


def extract_contacts(page_text):

    prompt = f"""
You extract structured leadership data from engineering firm websites.

Extract only:
Director of Engineering
Managing Principal
MEP Principal
BIM Manager
VDC Manager

Return JSON array:

[
 {{
  "name": "",
  "title": "",
  "role_type": "Decision Maker or Influencer"
 }}
]

TEXT:
{page_text[:10000]}
"""

    response = client.chat.completions.create(
        model=_model,
        temperature=_temperature,
        messages=[{"role": "user", "content": prompt}]
    )

    content = response.choices[0].message.content

    try:
        return json.loads(content)
    except:
        return []
