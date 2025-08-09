import os
from openai import OpenAI
import yaml
from pathlib import Path
from dotenv import load_dotenv

# Load config
with open("config.yaml", "r") as f:
    config = yaml.safe_load(f)

brand_url = config["brand_url"]

# Load environment from .env if present
load_dotenv()

# Initialize OpenAI client using environment variable OPENAI_API_KEY
api_key = os.getenv("OPENAI_API_KEY")
if not api_key:
    raise RuntimeError(
        "OPENAI_API_KEY is not set. Set it in your environment or in a .env file."
    )
client = OpenAI(api_key=api_key)

# Prompt
prompt = (
    f"Generate 30 distinct seed keywords for a digital marketing campaign for the brand website: {brand_url}.\n"
    "The brand combines intelligent AI automation with real-time insights to help brands grow faster,"
    " work smarter, and reach the right audience with ease."
    "\nReturn only the keyword list, one keyword per line, no numbering and no additional commentary."
)

# Call Chat Completions
response = client.chat.completions.create(
    model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
    messages=[{"role": "user", "content": prompt}],
    temperature=0.7,
)

keywords_text = response.choices[0].message.content.strip()
print("Seed Keywords:\n", keywords_text)

# Ensure directory exists and save output
Path("input").mkdir(parents=True, exist_ok=True)
with open("input/seed_keywords.txt", "w", encoding="utf-8") as f:
    f.write(keywords_text)
