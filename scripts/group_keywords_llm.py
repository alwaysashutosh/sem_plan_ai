import os
from pathlib import Path
import pandas as pd
from openai import OpenAI
from dotenv import load_dotenv

# Load environment from .env if present
load_dotenv()

# Initialize OpenAI client from environment
api_key = os.getenv("OPENAI_API_KEY")
if not api_key:
    raise RuntimeError(
        "OPENAI_API_KEY is not set. Set it in your environment or in a .env file."
    )
client = OpenAI(api_key=api_key)

# Load filtered keywords
df = pd.read_csv("data/filtered_keywords.csv")
keywords = df["Keyword"].dropna().astype(str).tolist()

# Construct LLM prompt
group_prompt = (
    "Group the following keywords into logical Google Ads Ad Groups. Use these 5 groups:\n"
    "1. Brand Terms\n"
    "2. Category Terms\n"
    "3. Competitor Terms\n"
    "4. Location-Based Queries\n"
    "5. Informational/Long-Tail Queries\n\n"
    "Respond in CSV format with columns: Group, Keyword, Suggested Match Type.\n"
    "Keywords:\n" + "\n".join(keywords)
)

# Call GPT
response = client.chat.completions.create(
    model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
    messages=[{"role": "user", "content": group_prompt}],
    temperature=0.3,
)

output = response.choices[0].message.content

# Save LLM response to CSV file
Path("reports").mkdir(parents=True, exist_ok=True)
with open("reports/ad_groups.csv", "w", encoding="utf-8") as f:
    f.write(output)

print("Ad Groups saved to reports/ad_groups.csv")
