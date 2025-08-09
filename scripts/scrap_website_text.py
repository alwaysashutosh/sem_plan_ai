import requests
from bs4 import BeautifulSoup
import yaml
from pathlib import Path
import urllib3
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

def normalize_url(url):
    if not url.startswith("http"):
        return "https://" + url
    return url

def scrape_text(url):
    url = normalize_url(url)
    try:
        r = requests.get(url, timeout=10, verify=False)
        soup = BeautifulSoup(r.text, 'html.parser')
        text = ' '.join(p.text for p in soup.find_all('p'))
        return text.strip()
    except Exception as e:
        return f"Error scraping {url}: {str(e)}"

# Load from config
with open("config.yaml", "r", encoding="utf-8") as f:
    config = yaml.safe_load(f)

brand_text = scrape_text(config.get('brand_url', ''))
competitor_text = scrape_text(config.get('competitor_url', ''))

Path("input").mkdir(parents=True, exist_ok=True)

with open("input/brand_content.txt", "w", encoding="utf-8") as f:
    f.write(brand_text)

with open("input/competitor_content.txt", "w", encoding="utf-8") as f:
    f.write(competitor_text)

print("Scraping complete.")
